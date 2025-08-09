from dataclasses import dataclass

import shared.enums


@dataclass
class MediaImportTaskEnqueued:
    progress_id: int
    source: shared.enums.ImportSourceType
