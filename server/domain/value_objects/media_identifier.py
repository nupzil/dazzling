from dataclasses import field, dataclass
from typing import Optional


@dataclass(frozen=True)
class MediaIdentifier:
    id: Optional[int] = field(default=None)
    sha1: Optional[str] = field(default=None)

    def __post_init__(self):
        if self.id is None and self.sha1 is None:
            raise ValueError("MediaIdentifier must be initialized with at least one of 'id' or 'name'.")
        if self.sha1 is not None:
            stripped_name = self.sha1.strip()
            if not stripped_name:
                raise ValueError("MediaIdentifier name in GroupIdentifier cannot be empty or just whitespace.")
            object.__setattr__(self, "name", stripped_name)

    def has_id(self) -> bool:
        return self.id is not None

    def has_sha1(self) -> bool:
        return self.sha1 is not None

    def __repr__(self):
        return f"MediaIdentifier(id={self.id!r}, name={self.sha1!r})"
