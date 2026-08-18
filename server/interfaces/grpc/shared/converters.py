from google.protobuf import timestamp_pb2, duration_pb2
from datetime import timezone


def fill_timestamp(msg, field: str, value) -> None:
    if value is None:
        return

    dt = value
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)

    ts = timestamp_pb2.Timestamp()
    ts.FromDatetime(dt)

    getattr(msg, field).CopyFrom(ts)


def to_rpc_duration(seconds: int) -> duration_pb2.Duration:
    return duration_pb2.Duration(seconds=seconds)
