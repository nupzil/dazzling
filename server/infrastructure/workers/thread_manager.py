import abc
import queue
import threading
import time
import logging
from typing import Callable, Set, Optional

_logger = logging.getLogger(__name__)


class Worker(abc.ABC):
    # 尝试获取一个任务并执行，如果没有获取到应该抛出错误，阻塞执行，应该设置超时时间
    @abc.abstractmethod
    def try_fetch_one_task_and_execute(self, stop_event: threading.Event) -> None: ...

    @abc.abstractmethod
    def clean(self) -> None: ...


# fixme 好像退出后, 无法重启了
class ThreadWorkerManager:
    def __init__(self, worker_factory: Callable[[int], Worker], max_workers: int = 1, idle_timeout: float = 600):

        if max_workers <= 0:
            raise ValueError("max_workers must be a positive integer.")
        if idle_timeout < 0:
            raise ValueError("idle_timeout cannot be negative.")

        self._max_workers = max_workers
        self._idle_timeout = idle_timeout
        self._worker_factory = worker_factory

        self._manager_lock = threading.Lock()
        self._worker_stop_event = threading.Event()
        self._active_threads: Set[threading.Thread] = set()
        self._started = False

    def is_running(self) -> bool:
        with self._manager_lock:
            self._active_threads = {t for t in self._active_threads if t.is_alive()}
            return self._started and bool(self._active_threads)

    def start(self):
        with self._manager_lock:
            if self._started:
                _logger.info("ThreadWorkerManager is already started.")
                return

            _logger.info("Starting ThreadWorkerManager.")
            self._worker_stop_event.clear()
            self._active_threads.clear()
            for i in range(self._max_workers):
                worker_name = f"Worker-{i + 1}"
                t = threading.Thread(target=self._run_worker_loop, args=(i + 1, worker_name), daemon=False)
                self._active_threads.add(t)
                t.start()
                _logger.info(f"Started worker thread: {t.name}")

            self._started = True
            _logger.info(f"ThreadWorkerManager started with {len(self._active_threads)} workers.")

    def stop(self, timeout: Optional[float] = None):
        with self._manager_lock:
            if not self._started:
                _logger.info("ThreadWorkerManager is not running.")
                return
            _logger.info("Stopping ThreadWorkerManager.")
            self._worker_stop_event.set()
            threads_to_join = list(self._active_threads)
        if not threads_to_join:
            _logger.info("No active worker threads to join.")
            return

        _logger.info(
            f"Signaled {len(threads_to_join)} worker threads to stop. Waiting for them to join (timeout={timeout}s)."
        )
        for i, t in enumerate(threads_to_join):
            if t.is_alive():
                _logger.debug(f"Joining worker thread {t.name} ({i + 1}/{len(threads_to_join)})...")
                t.join(timeout=timeout)
                if t.is_alive():
                    _logger.warning(f"Worker thread {t.name} did not terminate gracefully within {timeout}s.")
                else:
                    _logger.debug(f"Worker thread {t.name} terminated gracefully.")

        with self._manager_lock:
            self._active_threads.clear()
            self._started = False
        _logger.info("ThreadWorkerManager stopped.")

    def _run_worker_loop(self, worker_id: int, worker_name: str):
        worker_instance = self._worker_factory(worker_id)
        try:
            _logger.info(f"{worker_name} starting.")
            _logger.debug(f"{worker_name} instantiated its Worker object.")
            last_activity_time = time.time()
            while not self._worker_stop_event.is_set():
                try:
                    worker_instance.try_fetch_one_task_and_execute(self._worker_stop_event)
                    last_activity_time = time.time()
                    _logger.debug(f"{worker_name} completed a run cycle.")

                except queue.Empty as e:
                    # 队列已经空了，等待一段时间退出线程
                    pass
                except Exception as e:
                    _logger.error(f"{worker_name} caught unhandled exception in Worker.run(): {e}", exc_info=True)
                    break
                if self._idle_timeout is not None and (time.time() - last_activity_time > self._idle_timeout):
                    _logger.info(f"{worker_name} idle for too long ({self._idle_timeout}s). Shutting down.")
                    break

                if not self._worker_stop_event.is_set():
                    time.sleep(0.01)

        except Exception as e:
            _logger.critical(
                f"{worker_name} failed to instantiate Worker object or crashed immediately: {e}", exc_info=True
            )
        finally:
            _logger.info(f"{worker_name} exiting.")
            self._started = False
            worker_instance.clean()

        # 不要马上退出，稍微等等
        time.sleep(2)
        self._started = False
