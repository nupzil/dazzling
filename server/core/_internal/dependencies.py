import inspect
from typing import Any, Type, TYPE_CHECKING

from domain.repositories.group_repo import IGroupRepository
from domain.repositories.media_repo import IMediaRepository
from domain.repositories.tag_repo import ITagRepository
from domain.services import MediaService
from domain.services.group_service import GroupService
from domain.services.tag_service import TagService
from infrastructure.config import ConfigManager
from infrastructure.persistence.repositories.media_repository import MediaRepository
from infrastructure.scheduler import SchedulerService
from application.assembler import MediaResponseAssembler
from infrastructure.messaging.interfaces.eventbus import EventBus
from infrastructure.storage.media_storage import MediaPathResolver
from infrastructure.media.similarity_engine import SimilarityService
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory
from infrastructure.storage.oss import OSSURLResolver, ObjectStorageClient
from application.services.random_media.random_media_service import RandomMediaService
from application.services.media_import.media_import_orchestrator import MediaImportOrchestrator
from application.services.media_import.media_processing_coordinator import MediaProcessingCoordinator
from infrastructure.persistence.repositories import TagRepository, GroupRepository

if TYPE_CHECKING:
    from .context import AppContext


# 所有的依赖都将放在这里一份，包含部分 context 中的
# 注入是按照参数名注入的, 需要保证需要注入的地方, 对应的参数名与此处相同
class Dependencies:
    event_bus: EventBus
    config_manager: ConfigManager

    oss_url_resolver: OSSURLResolver
    scheduler_service: SchedulerService
    similarity_service: SimilarityService
    unit_of_work_factory: UnitOfWorkFactory
    object_storage_client: ObjectStorageClient
    media_path_resolver: MediaPathResolver
    media_import_orchestrator: MediaImportOrchestrator
    media_response_assembler: MediaResponseAssembler

    random_media_service: RandomMediaService
    media_processing_coordinator: MediaProcessingCoordinator

    tag_repo: ITagRepository
    group_repo: IGroupRepository
    media_repo: IMediaRepository

    tag_service: TagService
    group_service: GroupService
    media_service: MediaService


async def build_dependencies(context: "AppContext"):
    deps = Dependencies()

    deps.event_bus = context.event_bus
    deps.config_manager = context.config_manager
    deps.scheduler_service = context.scheduler_service
    deps.similarity_service = context.similarity_service
    deps.unit_of_work_factory = context.unit_of_work_factory
    deps.object_storage_client = context.object_storage_client
    deps.media_import_orchestrator = context.media_import_orchestrator
    deps.media_processing_coordinator = context.media_processing_coordinator

    deps.oss_url_resolver = instantiate_with_deps(OSSURLResolver, deps)
    deps.media_path_resolver = instantiate_with_deps(MediaPathResolver, deps)
    deps.media_response_assembler = instantiate_with_deps(MediaResponseAssembler, deps)
    deps.random_media_service = instantiate_with_deps(RandomMediaService, deps)

    deps.tag_repo = TagRepository()
    deps.group_repo = GroupRepository()
    deps.media_repo = MediaRepository()

    deps.tag_service = TagService(tag_repo=deps.tag_repo)
    deps.group_service = GroupService(group_repo=deps.group_repo)
    deps.media_service = MediaService(media_repo=deps.media_repo, group_repo=deps.group_repo)

    return deps


def instantiate_with_deps(cls: Type, source: Any) -> Any:
    return cls(**extract_matching_args(cls, source))


def extract_matching_args(cls: Type, source: Dependencies) -> dict[str, Any]:
    sig = inspect.signature(cls.__init__)
    params = [
        name
        for name in sig.parameters
        if name != "self"
           and sig.parameters[name].kind
           in (
               inspect.Parameter.POSITIONAL_OR_KEYWORD,
               inspect.Parameter.KEYWORD_ONLY,
           )
    ]

    result = {}
    missing = []

    for name in params:
        if hasattr(source, name):
            result[name] = getattr(source, name)
        else:
            missing.append(name)

    if missing:
        raise ValueError(f"{cls.__name__} 缺少初始化所需的依赖项: {', '.join(missing)}")

    return result
