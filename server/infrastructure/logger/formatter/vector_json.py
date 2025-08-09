import json
import logging
import time


class VectorJsonFormatter(logging.Formatter):
    """Vector 友好的 JSON 日志格式化器 (直接输出到 stdout)"""

    def format(self, record):
        # 构建基本日志结构
        # 注意：timestamp、level、trace_id、message、span_id、parent_span_id 这几个字段在 vector 中是有处理的，不要乱改
        log_entry = {
            "timestamp": int(time.time()),
            "level": record.levelname,
            "trace_id": getattr(record, "trace_id", "N/A"),
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }

        # 添加异常信息
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)

        # 添加额外的自定义字段
        if hasattr(record, "extra") and isinstance(record.extra, dict):
            log_entry.update(record.extra)

        return json.dumps(log_entry)
