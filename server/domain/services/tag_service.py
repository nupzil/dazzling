from dataclasses import dataclass

from domain.repositories.tag_repo import ITagRepository


@dataclass
class TagService:

    def __init__(self, tag_repo: ITagRepository):
        self.tag_repo = tag_repo

    async def merge_tags(self, session, source_ids: list[int], target_id: int):
        await self.tag_repo.merge_associations(session, from_tag_ids=source_ids, to_tag_id=target_id)
        await self.tag_repo.delete_many(session, tag_ids=source_ids)
