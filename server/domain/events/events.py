from dataclasses import dataclass

import shared.enums


@dataclass
class MediaImported:
    type: shared.enums.MediaType
