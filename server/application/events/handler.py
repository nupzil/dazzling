from dataclasses import dataclass

from core import register_event_handler, HandlerProtocol
from application.events.events import MediaImportTaskEnqueued
from application.services.media_import.media_processing_coordinator import MediaProcessingCoordinator


@register_event_handler(MediaImportTaskEnqueued)
@dataclass
class ImportMediaEventHandler(HandlerProtocol):
    media_processing_coordinator: MediaProcessingCoordinator

    async def handle(self, event: MediaImportTaskEnqueued) -> None:
        self.media_processing_coordinator.start()
