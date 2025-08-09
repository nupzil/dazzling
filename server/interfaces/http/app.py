from litestar import Litestar
from litestar.di import Provide
from typing import Awaitable, Callable, cast

from litestar.handlers import HTTPRouteHandler
from litestar.openapi import OpenAPIConfig
from litestar.middleware import DefineMiddleware
from litestar.openapi.plugins import RedocRenderPlugin
from litestar.plugins.pydantic import PydanticInitPlugin, PydanticSchemaPlugin
from litestar.types import Method
from litestar.types.internal_types import PathParameterDefinition

from interfaces.http.api import routes
from core import LifecycleCoordinator, AppContext
from core.version import APP_NAME, APP_SUMMARY, VERSION
from interfaces.http.middlewares import TraceMiddleware
from interfaces.http.deps import get_global_dependencies
from interfaces.http.exception import exception_handler_factory


# 使用函数名作为操作ID，需要服务端保证其路由处理函数的名称唯一并有辨识度
def gen_openapi_operation_id(
    route_handler: HTTPRouteHandler,
    http_method: Method,
    path_components: list[str | PathParameterDefinition],
) -> str:
    return route_handler.handler_name


def create_http_server(coordinator: LifecycleCoordinator, on_shutdown: Callable[[], Awaitable[None]]) -> Litestar:
    context = cast(AppContext, coordinator.context)

    trace_middleware = DefineMiddleware(TraceMiddleware, idgen=lambda: context.idgen.generate_id())
    app = Litestar(
        logging_config=None,
        route_handlers=routes,
        on_shutdown=[on_shutdown],
        middleware=[trace_middleware],
        plugins=[
            PydanticInitPlugin(prefer_alias=True),
            PydanticSchemaPlugin(prefer_alias=True),
        ],
        dependencies=get_global_dependencies()
        | {
            "config": Provide(lambda: context.config_manager.get_config(), sync_to_thread=False),
            "query_dispatcher": Provide(lambda: coordinator.query_dispatcher, sync_to_thread=False),
            "command_dispatcher": Provide(lambda: coordinator.command_dispatcher, sync_to_thread=False),
        },
        openapi_config=OpenAPIConfig(
            path="/docs",
            title=APP_NAME,
            version=VERSION,
            description=APP_SUMMARY,
            render_plugins=[RedocRenderPlugin()],
            operation_id_creator=gen_openapi_operation_id,
        ),
        exception_handlers={Exception: exception_handler_factory(config_manager=context.config_manager)},
    )

    return app
