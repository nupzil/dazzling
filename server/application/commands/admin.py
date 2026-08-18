import asyncio
from dataclasses import dataclass

from application.contracts.commands.admin import FindSimilarClusterCommand
from core import HandlerProtocol
from infrastructure.media.similarity_engine import SimilarityService
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory
from infrastructure.framework.decorators.decorator import register_command_handler
from application.contracts.commands import ImportMediaCommand, StartupImportQueueConsumeCommand, UploadMediaCommand
from application.services.media_import.media_import_orchestrator import MediaImportOrchestrator
from application.services.media_import.media_processing_coordinator import MediaProcessingCoordinator


@register_command_handler(ImportMediaCommand)
@dataclass
class ImportMediasCommandHandler(HandlerProtocol):
    media_import_orchestrator: MediaImportOrchestrator
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: ImportMediaCommand) -> dict[str, int]:
        return await self.media_import_orchestrator.touch_import(session_factory=self.unit_of_work_factory)


@register_command_handler(StartupImportQueueConsumeCommand)
@dataclass
class StartupImportQueueConsumeCommandHandler(HandlerProtocol):
    media_processing_coordinator: MediaProcessingCoordinator

    async def handle(self, command: StartupImportQueueConsumeCommand) -> None:

        await asyncio.to_thread(self.media_processing_coordinator.start)


@register_command_handler(FindSimilarClusterCommand)
@dataclass
class StartupImportQueueConsumeCommandHandler(HandlerProtocol):
    similarity_service: SimilarityService

    async def handle(self, command: FindSimilarClusterCommand) -> None:
        top = command.top_k
        tld = command.threshold

        if command.task_type == "image":
            await self.similarity_service.build_image_similarity_cluster(thresholds=tld, top_k=top)
        elif command.task_type == "video":
            await self.similarity_service.build_video_similarity_cluster(thresholds=tld, top_k=top)
        else:
            raise NotImplementedError("不支持的任务类型")


@register_command_handler(UploadMediaCommand)
@dataclass
class UploadMediasCommandHandler(HandlerProtocol):
    media_import_orchestrator: MediaImportOrchestrator
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: UploadMediaCommand) -> None:
        await self.media_import_orchestrator.upload_files(session_factory=self.unit_of_work_factory, command=command)
