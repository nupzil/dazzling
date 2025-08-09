import sys
import glob
import logging
import importlib.util
from pathlib import Path
from typing import TypeVar, Generic, Awaitable
from typing import Union, Set, Optional, List, Callable, Any

from infrastructure.framework.core.lifecycle import Lifecycle
from infrastructure.framework.core.dispatcher import Dispatcher
from infrastructure.framework.core.context import ContextAbstract
from infrastructure.framework.impl.default_despatcher import DefaultDispatcher
from infrastructure.framework.decorators.handler import default_handler_factory
from infrastructure.framework.hooks.hooks import LifecycleHookManager, LifecyclePhase
from infrastructure.framework.decorators.decorator import REGISTERED_QUERY_HANDLERS, REGISTERED_COMMAND_HANDLERS

_logger = logging.getLogger(__name__)

C = TypeVar("C", bound=ContextAbstract)

HandlerFactory = Callable[[Callable, C], Callable[[Any], Awaitable[Any]]]


class LifecycleCoordinator(Generic[C]):
    def __init__(
        self,
        *,
        context: Optional[C] = None,
        query_dispatcher: Optional[Dispatcher] = None,
        command_dispatcher: Optional[Dispatcher] = None,
        handler_factory: Optional[HandlerFactory[C]] = None,
    ):
        self.context: C = context or ContextAbstract()
        self.query_dispatcher: Dispatcher = query_dispatcher or DefaultDispatcher()
        self.command_dispatcher: Dispatcher = command_dispatcher or DefaultDispatcher()
        self._handler_factory_fn: HandlerFactory[C] = handler_factory or default_handler_factory

        self._lifecycles: List[Lifecycle[C]] = []
        self._dynamic_import_paths: Set[str] = set()
        self._hook_manager: LifecycleHookManager = LifecycleHookManager()

    async def setup(self):
        await self._hook_manager.run(LifecyclePhase.BEFORE_SETUP, self.context)

        _logger.info("Application setup phase started.")

        # 执行各个层的 setup 方法，在 setup 阶段后 context 才是完整的。
        for lifecycle in self._lifecycles:
            await lifecycle.setup(self.context)

        # 检查全局资源是否都成功赋值了
        self.context.validate()

        _logger.info("AppContext validated successfully.")

        # 动态导入模块实现注册
        self._import_dynamic_modules()

        # 执行 Query 与 Command Handler 的注册
        for event_type, fn_factory in REGISTERED_QUERY_HANDLERS:
            handle = self._handler_factory_fn(fn_factory, self.context)
            self.query_dispatcher.subscribe(event_type, handle)

        for event_type, fn_factory in REGISTERED_COMMAND_HANDLERS:
            handle = self._handler_factory_fn(fn_factory, self.context)
            self.command_dispatcher.subscribe(event_type, handle)

        # 执行 hooks
        await self._hook_manager.run(LifecyclePhase.AFTER_SETUP, context=self.context)
        _logger.info("Application setup phase completed.")

    async def shutdown(self):
        await self._hook_manager.run(LifecyclePhase.BEFORE_SHUTDOWN, context=self.context)
        _logger.info("Application shutdown phase started.")

        for lifecycle in reversed(self._lifecycles):
            await lifecycle.shutdown(self.context)

        _logger.info("Application shutdown phase completed.")
        await self._hook_manager.run(LifecyclePhase.AFTER_SHUTDOWN, context=self.context)

    def register_lifecycle(self, lifecycle: Lifecycle[C]) -> None:
        """需要严格控制注册顺序"""
        self._lifecycles.append(lifecycle)

    def register_hook(self, phase: LifecyclePhase, func: Callable[[C], Awaitable[None]]) -> None:
        self._hook_manager.register(phase, func)

    def register_dynamic_import_paths(self, paths: Union[str, list[str]]):
        """模块内不能使用相对路径哦，可以是相对于cwd的相对路径、glob 模式"""
        for path in [paths] if isinstance(paths, str) else paths:
            self._dynamic_import_paths.add(path)

    def _import_dynamic_modules(self) -> None:
        _logger.info("Starting dynamic module imports.")
        resolved_module_paths = []
        for path_pattern in self._dynamic_import_paths:
            matched = glob.glob(path_pattern, recursive=True)
            resolved_module_paths.extend(Path(f).resolve() for f in matched if f.endswith(".py"))

        if not resolved_module_paths:
            _logger.info("No dynamic modules found for import.")
            return

        for module_abs_path in set(resolved_module_paths):
            module_name = f"__dynamic_module_{hash(str(module_abs_path))}"
            rel_path = module_abs_path.relative_to(Path.cwd())
            if module_name in sys.modules:
                _logger.debug(f"Module '{module_name}' from '{rel_path}' already loaded. Skipping.")
                continue

            spec = importlib.util.spec_from_file_location(module_name, str(module_abs_path))
            if spec is None or spec.loader is None:
                _logger.error(f"Could not get spec/loader for module: {rel_path}")
                raise ImportError(f"Cannot import module from {rel_path}: Invalid spec or loader.")

            module = importlib.util.module_from_spec(spec=spec)
            spec.loader.exec_module(module)
            sys.modules[module_name] = module
            _logger.info(f"Dynamically imported module: {rel_path}")
