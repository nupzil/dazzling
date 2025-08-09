import asyncio
from dataclasses import dataclass

from core import HandlerProtocol
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory
from infrastructure.framework.decorators.decorator import register_command_handler
from application.contracts.commands import ImportMediaCommand, StartupImportQueueConsumeCommand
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
