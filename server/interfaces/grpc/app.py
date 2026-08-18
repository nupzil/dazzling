import logging
from grpc import aio
from grpc_reflection.v1alpha import reflection

from core import LifecycleCoordinator, AppContext
from interfaces.grpc.services.media_analytics_service import MediaAnalyticsService
from interfaces.grpc.services.tag_service import TagService
from interfaces.grpc.services.media_service import MediaService
from interfaces.grpc.services.group_service import GroupService
from genproto.services import tag_service_pb2_grpc, tag_service_pb2
from genproto.services import media_service_pb2_grpc, media_service_pb2
from genproto.services import group_service_pb2_grpc, group_service_pb2
from genproto.services import media_analytics_service_pb2, media_analytics_service_pb2_grpc
from interfaces.grpc.interceptor.trace_interceptor import TraceInterceptor
from interfaces.grpc.interceptor.error_interceptor import ErrorInterceptor

from grpc_health.v1 import health, health_pb2_grpc, health_pb2

_logger = logging.getLogger(__name__)


def create_grpc_server(coordinator: LifecycleCoordinator[AppContext]) -> aio.Server:
    server = aio.server(
        interceptors=[
            TraceInterceptor(),
            ErrorInterceptor(),
        ]
    )
    health_servicer = health.HealthServicer()
    health_pb2_grpc.add_HealthServicer_to_server(health_servicer, server)

    q_dispatcher = coordinator.query_dispatcher
    c_dispatcher = coordinator.command_dispatcher

    tag_service = TagService(query_dispatcher=q_dispatcher, command_dispatcher=c_dispatcher)
    tag_service_pb2_grpc.add_TagServiceServicer_to_server(tag_service, server)

    group_service = GroupService(query_dispatcher=q_dispatcher, command_dispatcher=c_dispatcher)
    group_service_pb2_grpc.add_GroupServiceServicer_to_server(group_service, server)

    media_service = MediaService(query_dispatcher=q_dispatcher, command_dispatcher=c_dispatcher)
    media_service_pb2_grpc.add_MediaServiceServicer_to_server(media_service, server)

    media_service = MediaAnalyticsService(query_dispatcher=q_dispatcher, command_dispatcher=c_dispatcher)
    media_analytics_service_pb2_grpc.add_MediaAnalyticsServiceServicer_to_server(media_service, server)

    service_names = (
        health.SERVICE_NAME,
        tag_service_pb2.DESCRIPTOR.services_by_name["TagService"].full_name,
        group_service_pb2.DESCRIPTOR.services_by_name["GroupService"].full_name,
        media_service_pb2.DESCRIPTOR.services_by_name["MediaService"].full_name,
        media_analytics_service_pb2.DESCRIPTOR.services_by_name["MediaAnalyticsService"].full_name,
        reflection.SERVICE_NAME,
    )

    reflection.enable_server_reflection(service_names, server)

    config = coordinator.context.config_manager.get_config()

    server.add_insecure_port(f"[::]:{config.grpc_port}")
    health_servicer.set("", health_pb2.HealthCheckResponse.SERVING)
    _logger.info(f"gRPC running on http://0.0.0.0:{config.grpc_port}")
    return server
