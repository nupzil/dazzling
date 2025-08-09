import sys
import logging
import logging.config

from infrastructure.config import ConfigManager
from infrastructure.logger.formatter.dev import DevFormatter
from infrastructure.logger.filters.trace_filter import TraceIDFilter
from infrastructure.logger.formatter.vector_json import VectorJsonFormatter


def setup_logging(config_manager: ConfigManager):
    logger = logging.getLogger()
    config = config_manager.get_config()

    # 移除所有现有处理程序
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)

    # 创建控制台处理程序 (输出到 stdout)
    handler = logging.StreamHandler(sys.stdout)

    if config.is_debug:
        handler.setFormatter(DevFormatter())
    else:
        handler.setFormatter(VectorJsonFormatter())

    # 添加 trace_id 过滤器
    handler.addFilter(TraceIDFilter())

    logger.addHandler(handler)

    # 设置日志级别
    logger.setLevel(config.log_level.upper())

    # 第三方库的日志级别控制
    # logging.getLogger("sqlalchemy").setLevel("WARNING")
    # logging.getLogger("pika").setLevel(logging.WARNING)
    # logging.getLogger("tzlocal").setLevel(logging.WARNING)
    # logging.getLogger("aio_pika").setLevel(logging.WARNING)
    # logging.getLogger("uvicorn.access").setLevel("WARNING")

    if not config.is_debug:
        import infrastructure.logger.sql_logger  # noqa: F401

        logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
        sql_logger = logging.getLogger("structured_sql")
        sql_logger.setLevel(config.log_level.upper())
        sql_logger.addHandler(handler)
        sql_logger.propagate = False
    else:
        logging.getLogger("sqlalchemy.engine").propagate = False
        # 使用 ANSI 转义码添加颜色：绿色背景 + 黑色文字
        colored_env = f"\033[1;30;42m 运行环境: {config.run_env.upper()} \033[0m"
        logger.info(colored_env)
