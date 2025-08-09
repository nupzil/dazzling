from .context import AppContext
from infrastructure.config import ConfigManager
from .dependencies import extract_matching_args
from infrastructure.logger.core import setup_logging
from .decorator import REGISTERED_TASKS_HANDLERS, REGISTERED_EVENT_HANDLERS


def logger_setup_hooks(context: AppContext):
    context.config_manager = ConfigManager()
    setup_logging(context.config_manager)


async def auto_register_handler_hooks(context: AppContext):
    # 注册领域事件与应用层的事件
    for event, handler_cls in REGISTERED_EVENT_HANDLERS:
        kwargs = extract_matching_args(handler_cls, context.dependencies)
        func = handler_cls(**kwargs).handle
        context.event_bus.subscribe(event, func)

    # 注册定时任务
    for task_handler_cls in REGISTERED_TASKS_HANDLERS:
        kwargs = extract_matching_args(task_handler_cls, context.dependencies)
        task_definition = task_handler_cls(**kwargs).get_task_definition()
        context.scheduler_service.register_task(task_definition)

    # 启动事件中心
    await context.event_bus.start()

    # 启动定时任务
    await context.scheduler_service.start()
