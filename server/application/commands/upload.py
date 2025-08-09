from dataclasses import dataclass

from core import register_command_handler, HandlerProtocol
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory
from application.contracts.commands import UploadMediaCommand
from application.services.media_import.media_import_orchestrator import MediaImportOrchestrator


@register_command_handler(UploadMediaCommand)
@dataclass
class UploadMediasCommandHandler(HandlerProtocol):
    media_import_orchestrator: MediaImportOrchestrator
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: UploadMediaCommand) -> None:
        await self.media_import_orchestrator.upload_files(session_factory=self.unit_of_work_factory, command=command)
