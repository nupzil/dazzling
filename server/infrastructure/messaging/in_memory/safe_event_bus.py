import asyncio
import queue
import threading
from typing import Callable, List, Any, Dict, Optional


class SafeMemoryEventBus:
    """
    一个线程安全的发布-订阅事件总线。

    此 EventBus 的核心思想是通过一个线程安全的队列 (queue.Queue)
    来串行化所有事件发布和事件处理器管理操作，
    从而避免了对内部状态（如事件处理器字典）的直接锁竞争。

    事件的实际处理（如果涉及异步操作）会安全地提交到主事件循环中执行。整个模型不需要任何的锁，只需要依赖 queue.Queue
    """

    # 用于停止消费者线程的特殊命令
    _STOP_LOOP = "stop-loop"
    _ADD_HANDLER = "add-handler"
    _PUBLISH_EVENT = "publish-event"
    _REMOVE_HANDLER = "remove-handler"

    def __init__(self):
        # 用于承载所有操作的线程安全队列
        # 队列中的元素是元组 (操作类型, 数据)
        self._queue: queue.Queue[tuple[str, Any]] = queue.Queue()
        # 存储事件处理器，由 run_loop 线程独占式修改
        # 键是事件名称（str），值是对应的处理器函数列表
        self._handlers: Dict[str, List[Callable[[Any], Any]]] = {}
        # 运行事件循环的后台线程
        self._consumer_thread: Optional[threading.Thread] = None
        # 指向主事件循环的引用，用于将异步任务提交到主循环
        self._main_loop: Optional[asyncio.AbstractEventLoop] = None

    def start(self):
        """
        启动 EventBus 的后台消费者线程。
        必须在主事件循环启动且可用之后调用。
        """
        if self._consumer_thread and self._consumer_thread.is_alive():
            print("EventBus consumer thread is already running.")
            return
        try:
            # 尝试获取当前主线程的事件循环，以备后续提交异步任务
            self._main_loop = asyncio.get_running_loop()
        except RuntimeError:
            # 如果在没有运行事件循环的线程中调用，则需要注意
            print("Warning: No running asyncio event loop found. Async handlers might not work.")
            self._main_loop = None  # 明确设置为 None

        self._consumer_thread = threading.Thread(target=self._run_consumer_loop, daemon=True)
        self._consumer_thread.start()
        print("EventBus consumer thread started.")

    def stop(self):
        """
        停止 EventBus 的后台消费者线程。
        """
        if self._consumer_thread and self._consumer_thread.is_alive():
            self._queue.put((self._STOP_LOOP, None))  # 发送停止命令
            self._consumer_thread.join()  # 等待线程结束
            print("EventBus consumer thread stopped.")

    def publish(self, event_name: str, payload: Any):
        self._queue.put((self._PUBLISH_EVENT, (event_name, payload)))

    # 注意同步 handler 不要是耗时操作会阻塞事件循环
    def subscribe(self, event_name: str, handler: Callable[[Any], Any]):
        """
        注册一个事件处理器。此操作是线程安全的。
        处理器注册请求将被放入队列，等待消费者线程处理。
        """
        self._queue.put((self._ADD_HANDLER, (event_name, handler)))

    def unsubscribe(self, event_name: str, handler: Callable[[Any], Any]):
        """
        取消注册一个事件处理器。此操作是线程安全的。
        取消注册请求将被放入队列，等待消费者线程处理。
        """
        self._queue.put((self._REMOVE_HANDLER, (event_name, handler)))

    def _run_consumer_loop(self):
        """
        此方法在单独的消费者线程中运行，负责从队列中取出并处理所有操作。
        它独占性地管理 _handlers 字典。
        """
        while True:
            operation_type, payload = self._queue.get()

            if operation_type == self._STOP_LOOP:
                print("Consumer loop received stop command. Exiting.")
                break  # 退出循环，线程结束

            if operation_type == self._ADD_HANDLER:
                event_name, handler = payload
                # 使用 .setdefault() 确保列表存在
                self._handlers.setdefault(event_name, []).append(handler)
                print(f"Handler '{handler.__name__}' subscribed to '{event_name}'.")
            elif operation_type == self._REMOVE_HANDLER:
                event_name, handler = payload
                if event_name in self._handlers and handler in self._handlers[event_name]:
                    self._handlers[event_name].remove(handler)
                    # 如果列表变空，可以清理字典条目
                    if not self._handlers[event_name]:
                        del self._handlers[event_name]
                    print(f"Handler '{handler.__name__}' unsubscribed from '{event_name}'.")
                else:
                    print(
                        f"Warning: Handler '{handler.__name__}' not found for event '{event_name}' during unsubscribe."
                    )

            elif operation_type == self._PUBLISH_EVENT:
                event_name, data = payload
                handlers_to_execute = self._handlers.get(event_name)  # 获取事件对应的所有处理器
                if handlers_to_execute:
                    # 复制列表，避免在迭代时被其他操作修改（虽然这里因为单线程修改，理论上不会）
                    # 但作为一个好习惯，或者当 _handlers 是直接的列表时，会更安全
                    handlers_copy = list(handlers_to_execute)

                    if self._main_loop and self._main_loop.is_running():
                        # 将每个处理器的执行作为协程安全地提交到主事件循环
                        for handler in handlers_copy:
                            asyncio.run_coroutine_threadsafe(self._execute_handler(handler, data), self._main_loop)
                    else:
                        print(
                            f"Warning: No running asyncio loop to dispatch event '{event_name}'. Executing sync handlers directly (blocking consumer thread)."
                        )
                        # 如果没有主循环（或主循环未启动），同步处理器在这里同步执行
                        # 这会阻塞消费者线程，直到所有同步处理器执行完毕
                        for handler in handlers_copy:
                            if not asyncio.iscoroutinefunction(handler):
                                try:
                                    handler(data)
                                except Exception as e:
                                    print(f"Error executing sync handler '{handler.__name__}': {e}")
                            else:
                                print(
                                    f"Warning: Async handler '{handler.__name__}' for event '{event_name}' cannot be executed without a running event loop."
                                )
                else:
                    print(f"No handlers subscribed for event '{event_name}'.")
            self._queue.task_done()  # 告知队列一个任务已完成

    async def _execute_handler(self, handler: Callable[[Any], Any], data: Any):
        """
        在当前事件循环中执行单个事件处理器。
        这个方法将由 run_loop 线程安全地调度到主线程执行。
        """
        try:
            if asyncio.iscoroutinefunction(handler):
                await handler(data)
            else:
                # 对于同步处理器，直接调用，确保在主线程执行，不阻塞事件循环
                # 注意：如果同步处理器执行时间过长，仍会阻塞主事件循环
                handler(data)
        except Exception as e:
            print(f"Error executing event handler '{handler.__name__}' for event: {e}")
