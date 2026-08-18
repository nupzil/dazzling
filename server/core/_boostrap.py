from ._internal.context import AppContext
from ._internal.lifecycle import AppLifecycle
from ._internal.handler import handler_factory
from ._internal.hooks import logger_setup_hooks, auto_register_handler_hooks

from infrastructure.framework.hooks.hooks import LifecyclePhase
from infrastructure.framework.impl.lifecycle_coordinator import LifecycleCoordinator


async def boostrap() -> LifecycleCoordinator:
    framework = LifecycleCoordinator[AppContext](
        context=AppContext(),
        handler_factory=handler_factory,
    )

    # 注册顺序很重要
    framework.register_lifecycle(AppLifecycle())

    # Query 与 Command  - 这里只是添加信息，setup 方法中才会真正 import
    framework.register_dynamic_import_paths(paths="application/queries/*.py")
    framework.register_dynamic_import_paths(paths="application/commands/*.py")

    # 领域事件与应用层事件 - 这里只是添加信息，setup 方法中才会真正 import
    framework.register_dynamic_import_paths(paths="application/app_event_handlers/*.py")
    framework.register_dynamic_import_paths(paths="application/domain_event_handlers/*.py")
    # 定时任务
    framework.register_dynamic_import_paths(paths="application/tasks/*.py")

    # 最早进行日志的初始化
    framework.register_hook(LifecyclePhase.BEFORE_SETUP, logger_setup_hooks)
    # 处理定时任务与事件的注册（需要配合装饰器+register_dynamic_import_paths）
    framework.register_hook(LifecyclePhase.AFTER_SETUP, auto_register_handler_hooks)

    await framework.setup()
    return framework
