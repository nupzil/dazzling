import os
from pathlib import Path

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Configure(BaseSettings):
    model_config = SettingsConfigDict(
        extra="allow",
        env_file_encoding="utf-8",
        env_file=".env" if os.getenv("RUN_ENV") != "production" else None,
    )

    import_thread_idle_exit_time: int = Field(default=600, description="导入任务消费线程空闲退出时间（秒）")

    app_port: int = Field(default=8000, alias="APP_PORT", env="APP_PORT")
    grpc_port: int = Field(default=8100, alias="GRPC_PORT", env="GRPC_PORT")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL", env="LOG_LEVEL")
    enable_grpc: bool = Field(default=False, alias="ENABLE_GRPC", env="ENABLE_GRPC")
    instance_id: int = Field(default="1", alias="INSTANCE_ID", env="INSTANCE_ID", description="服务实例ID（序号）")
    run_env: str = Field(
        default="dev", alias="RUN_ENV", env="RUN_ENV", description="只有 'production' 是有效的其他的都是相反值"
    )

    # 对外路径
    # 对象存储服务在网关配置的路由
    oss_public_url: str = Field(..., alias="OSS_PUBLIC_URL", env="OSS_PUBLIC_URL")
    # 静态资源在网关配置的路由
    assets_public_url: str = Field(..., alias="ASSETS_PUBLIC_URL", env="ASSETS_PUBLIC_URL")
    assets_inner_url: str = Field(..., alias="ASSETS_INNER_URL", env="ASSETS_INNER_URL")
    # 当前服务在网关配置的路由
    server_public_url: str = Field(..., alias="SERVER_PUBLIC_URL", env="SERVER_PUBLIC_URL")

    # redis://{HOST}:{PORT}/${DB}
    redis_url: str = Field(..., alias="REDIS_DSN", env="REDIS_DSN")
    # {USER}:{PASSWORD}@{HOST}:{PORT}/{DB}
    postgres_dns: str = Field(..., alias="POSTGRES_DSN", env="POSTGRES_DSN")
    # amqp://{USER}:{PWD}@{HOST}:{PORT}{VIRTUAL_HOST}
    amqp_url: str = Field(..., alias="RABBITMQ_DSN", env="RABBITMQ_DSN")

    # 对外资源的有效期
    url_ttl: int = Field(default=3600, alias="STATIC_SIGN_TTL", env="STATIC_SIGN_TTL")
    # 静态资源 url 的签名密钥
    sign_secret: str = Field(..., alias="STATIC_SIGN_SECRET", env="STATIC_SIGN_SECRET")

    # 媒体文件存储目录（绝对路径）
    media_storage_path: Path = Field(..., alias="MEDIA_ASSETS_DIR", env="MEDIA_ASSETS_DIR")
    # 待导入的原始文件目录（绝对路径）
    import_source_path: Path = Field(..., alias="MEDIA_IMPORT_SOURCE_DIR", env="MEDIA_IMPORT_SOURCE_DIR")
    # 待导入处理中文件的目录（绝对路径）
    import_pending_path: Path = Field(..., alias="MEDIA_IMPORT_PENDING_DIR", env="MEDIA_IMPORT_PENDING_DIR")

    # 对象存储配置
    minio_endpoint: str = Field(..., alias="MINIO_ENDPOINT", env="MINIO_ENDPOINT")
    minio_access_key: str = Field(..., alias="MINIO_ACCESS_KEY", env="MINIO_ACCESS_KEY")
    minio_secret_key: str = Field(..., alias="MINIO_SECRET_KEY", env="MINIO_SECRET_KEY")
    # 长期存储桶
    minio_bucket: str = Field(..., alias="OSS_STORAGE_BUCKET", env="OSS_STORAGE_BUCKET")
    # 临时存储桶
    minio_temp_bucket: str = Field(..., alias="OSS_STORAGE_TEMP_BUCKET", env="OSS_STORAGE_TEMP_BUCKET")

    @property
    def is_debug(self) -> bool:
        return self.run_env != "production"

    @property
    def postgres_sync_url(self):
        return f"postgresql+psycopg://{self.postgres_dns}"

    @property
    def postgres_async_url(self):
        return f"postgresql+psycopg://{self.postgres_dns}"

    @model_validator(mode="after")
    def resolve_and_validate_paths(self):
        for attr in ["media_storage_path", "import_source_path", "import_pending_path"]:
            path: Path = getattr(self, attr)
            if not path.is_absolute():
                path = path.expanduser()
                if not path.is_absolute():
                    raise ValueError(f"{attr} need a absolute path")
            path = path.resolve(strict=False)
            setattr(self, attr, path)
        return self
