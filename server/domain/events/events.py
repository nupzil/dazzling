from dataclasses import dataclass, field
from datetime import datetime

import shared.enums
from shared.utils.timezone import now_utc


@dataclass
class MediaImported:
    type: shared.enums.MediaType


@dataclass(frozen=True)
class MediaTrashedEvent:
    media_ids: list[int]
    occurred_at: datetime = field(default_factory=now_utc)
