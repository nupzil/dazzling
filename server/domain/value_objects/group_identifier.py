from typing import Optional
from dataclasses import dataclass, field


@dataclass(frozen=True)
class GroupIdentifier:
    id: Optional[int] = field(default=None)
    name: Optional[str] = field(default=None)

    def __post_init__(self):
        if self.id is None and self.name is None:
            raise ValueError("GroupIdentifier must be initialized with at least one of 'id' or 'name'.")
        if self.name is not None:
            stripped_name = self.name.strip()
            if not stripped_name:
                raise ValueError("Group name in GroupIdentifier cannot be empty or just whitespace.")
            object.__setattr__(self, "name", stripped_name)

    def has_id(self) -> bool:
        return self.id is not None

    def has_name(self) -> bool:
        return self.name is not None

    def __repr__(self):
        return f"GroupIdentifier(id={self.id!r}, name={self.name!r})"
