import logging
import time
from datetime import datetime, date
from decimal import Decimal

from sqlalchemy import event
from sqlalchemy.engine import Engine

sql_logger = logging.getLogger("structured_sql")


def simplify_params(obj, max_depth=5):
    if max_depth <= 0:
        return "<max_depth_reached>"

    if isinstance(obj, (str, int, float, bool)) or obj is None:
        return obj
    elif isinstance(obj, (list, tuple)):
        return [simplify_params(item, max_depth - 1) for item in obj]
    elif isinstance(obj, dict):
        return {str(k): simplify_params(v, max_depth - 1) for k, v in obj.items()}
    elif hasattr(obj, "__class__") and type(obj).__module__ == "sqlalchemy.dialects.postgresql.json":
        # 特别处理 Jsonb 对象（SQLAlchemy）
        try:
            return simplify_params(dict(obj), max_depth - 1)
        except:
            return {"error": "Failed to convert Jsonb"}
    elif hasattr(obj, "__dict__"):
        # 普通对象转为 dict
        return {k: simplify_params(v, max_depth - 1) for k, v in obj.__dict__.items() if not k.startswith("_")}
    else:
        try:
            return repr(obj)
        except:
            return f"<unserializable:{type(obj).__name__}>"


@event.listens_for(Engine, "before_cursor_execute")
def before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    context._query_start_time = time.time()


@event.listens_for(Engine, "after_cursor_execute")
def after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    elapsed = round((time.time() - context._query_start_time) * 1000, 3)  # ms

    # 奇怪怎么搞都是 Object of type Jsonb is not JSON serializable，先注释掉
    # 项目中使用了jsonb 存储，这里需要处理否则可能会报错
    # try:
    #     safe_params = simplify_params(parameters)
    # except Exception:
    #     safe_params = {"error": "无法解析参数", "type": str(type(parameters))}

    sql_logger.info(
        "SQL executed",
        extra={
            "extra": {
                "event": "sql.executed",
                "sql_template": statement,
                # "params": safe_params,
                "duration_ms": elapsed,
            }
        },
    )
