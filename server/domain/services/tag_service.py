from typing import Optional, List

from domain.entities import TagEntity
from sqlalchemy.ext.asyncio import AsyncSession
from shared.exceptions import NotFoundError, AlreadyExistsError

from domain.value_objects import TagIdentifier
from infrastructure.persistence.repositories import TagRepository


class TagService:
    @classmethod
    async def create(cls, *, session: AsyncSession, name: str) -> TagEntity:
        normalized_name = TagEntity.normalize_and_validate_name(raw_tag_name=name)

        if await TagRepository.exists(session, identifier=TagIdentifier(name=normalized_name)):
            raise AlreadyExistsError(f"标签名 '{normalized_name}' 已存在")

        entity = TagEntity(id=None, name=normalized_name, created_at=None)
        entity = await TagRepository.insert(session, entity=entity)
        return entity

    @classmethod
    async def update_name(cls, *, session: AsyncSession, tag_id: int, new_name: str) -> TagEntity:
        new_name = TagEntity.normalize_and_validate_name(raw_tag_name=new_name)

        result: Optional[TagEntity] = await TagRepository.get_item(session=session, identifier=TagIdentifier(id=tag_id))
        if not result:
            raise NotFoundError(f"找不到对应的标签: {tag_id}")

        if await TagRepository.exists(session, identifier=TagIdentifier(name=new_name)):
            raise AlreadyExistsError(f"标签名 '{new_name}' 已存在")

        result.rename(new_name=new_name)
        await TagRepository.update(session, tag=result)
        return result

    @classmethod
    async def delete(cls, session: AsyncSession, identifier: TagIdentifier) -> None:
        if not await TagRepository.exists(session, identifier=identifier):
            return
        await TagRepository.delete(session, identifier=identifier)

    @classmethod
    async def merge(
        cls, session: AsyncSession, target_identifier: TagIdentifier, sources_identifiers: List[TagIdentifier]
    ):
        # 检测目标标签是否存在
        target_tag: Optional[TagEntity] = await TagRepository.get_item(session=session, identifier=target_identifier)
        if target_tag is None:
            raise NotFoundError(f"目标标签不存在 {target_identifier.id or target_identifier.name}")

        # 检测源标签是否都存在
        found_source_tags = await TagRepository.get_list(session=session, tag_identifiers=sources_identifiers)
        # todo 修复 tagIdentifier 的支持
        if len(found_source_tags) != len(sources_identifiers):
            found_identifiers_set = {ident.id for ident in found_source_tags}
            missing_identifiers = [ident for ident in sources_identifiers if ident.id not in found_identifiers_set]
            raise NotFoundError(
                "源标签中存在未找到的标签，无法执行合并操作", details={"missing_identifiers": missing_identifiers}
            )

        to_tag_id = target_tag.id
        from_tag_ids = [tag.id for tag in found_source_tags]
        await TagRepository.rebind_references(session=session, from_tag_id=from_tag_ids, to_tag_id=to_tag_id)
        await TagRepository.batch_delete(session=session, tag_ids=from_tag_ids)

    @classmethod
    async def remove_medias(cls, session: AsyncSession, tag_id: int, media_ids: List[int]):
        target: Optional[TagEntity] = await TagRepository.get_item(session=session, identifier=TagIdentifier(id=tag_id))
        if target is None:
            raise NotFoundError(f"目标标签不存在 {tag_id}")

        await TagRepository.bulk_remove_medias(session=session, tag_id=tag_id, media_ids=media_ids)
