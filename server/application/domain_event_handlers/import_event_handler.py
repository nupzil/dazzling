from domain.events.events import MediaImported
from core import register_event_handler, HandlerProtocol


@register_event_handler(MediaImported)
class ImportMediaEventHandler(HandlerProtocol):

    async def handle(self, event: MediaImported) -> None:
        print(f"成功导入一个媒体文件：{event.type} 类型")
