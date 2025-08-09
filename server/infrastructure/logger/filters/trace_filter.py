import logging

from infrastructure.tracing.trace_id import get_trace_id


class TraceIDFilter(logging.Filter):

    def filter(self, record):
        record.trace_id = get_trace_id() or "-"
        return True
