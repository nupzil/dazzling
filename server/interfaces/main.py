import asyncio
import uvicorn

from core import boostrap, AppContext
from interfaces.grpc.app import create_grpc_server
from interfaces.http.app import create_http_server


async def main():
    # 此时已经完成了 setup 阶段了
    framework = await boostrap()

    # 启动 grpc 服务
    grpc = create_grpc_server(coordinator=framework)
    await grpc.start()
    grpc_task = asyncio.create_task(grpc.wait_for_termination())

    # 融合 grpc 的 shutdown 方法
    async def shutdown():
        await grpc.stop(grace=5)
        await grpc_task
        await framework.shutdown()

    context = framework.context
    assert isinstance(context, AppContext)
    conf = context.config_manager.get_config()

    http = create_http_server(coordinator=framework, on_shutdown=shutdown)
    config = uvicorn.Config(http, host="0.0.0.0", port=conf.app_port, log_config=None, loop="asyncio")
    await uvicorn.Server(config).serve()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
