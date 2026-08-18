# Dazzling

Dazzling 是一个媒体管理系统，包含：

- Web 管理界面
- Python 后端服务
- iOS 客户端（计划中）

<img src="./assets/web-page.jpg" width="800">

## 支持功能

1. 媒体的标签（tag）与分组（group）体系
2. 收藏（favorite）、回收站（trash）功能
3. 相似媒体查询（内部媒体的互相查询，后续可能支持上传外部媒体查询系统相似的媒体），计算相似媒体集合
4. 无用户系统与权限控制（适用于本地私有部署）
5. 一键 Docker 部署支持

## 部署指南

使用 **Docker Compose** 进行部署，但前期需进行部分初始化工作。

**部署前，请先复制并配置环境变量文件：**

```bash
cp env.template .env
```
随后按需编辑 .env，Docker Compose 将自动使用其中的配置。

### 1. 启动基础组件

请先单独启动以下服务并完成初始化：

#### MinIO（对象存储）

```bash
docker compose up minio
```

* 创建两个桶，然后配置到 .env 中，详见 .env 文件
* 配置 AccessKey / SecretKey（在 .env 中定义）

#### RabbitMQ（消息队列）

```bash
docker compose up rabbitmq
```

* 启动后需创建 VIRTUAL_HOST（注意不要添加斜杠 /）
* 初始密码配置在 .env 中，需要先修改 .env 再启动服务

### 2. 启动主服务

由于当前 server 的 Dockerfile 未包含数据库迁移逻辑，需要先手动进行数据库迁移：

```bash
# 方式一：容器中执行
docker compose up server         # 启动后容器会因缺表报错退出
docker exec -it dazzling_server bash
pixi run autogenerate
pixi run upgrade

# 方式二：本地执行（推荐）
pixi install                     # 安装 Python 虚拟环境与依赖
pixi run autogenerate
pixi run upgrade
```

gRPC 代码生成，目前 gRPC 的支持是将生成的 gRPC 代码作为一个独立的 Python 包来实现的（会将其路径设置到环境变量中）

目前并没有在 Dockerfile 中进行生成，如果有需要需要手动执行命令生成最新的代码（如果没有用到 gRPC 接口不需要的，主要是 iOS 客户端使用）

```
cd ./server && ./scripts/genproto.sh python      
```

部署完成可以通过 http://127.0.0.1:8080 访问服务管理页面：minio、rabbitMQ、seq 等。  

## 配置说明

所有服务配置集中在 .env 文件中，Docker Compose 会自动注入环境变量。

* `.env`: 主要配置项
* `docker-compose.yaml`: 服务声明与容器设置

## 依赖服务说明

### 必须服务

* OpenResty 用作网关，处理静态资源访问与验签逻辑
* MinIO OSS 对象存储，仅存储视频封面和上传文件使用。媒体文件未存入 MinIO，以便后续支持原始文件直接处理。
* RabbitMQ 用于导入任务的异步解耦，同时作为领域事件传递机制。导入任务失败会进入死信队列同时也会写入数据库，但需人工处理
* Redis 当前仅用于分布式锁（但任务消费仍为单线程，涉及 vgg、resnet 多线程需仔细评估测试），未来可扩展用于缓存。可选移除
* postgres 主数据库，存储媒体、标签、特征数据等

### 可选服务

* seq 主要使用日志功能，目前只有 Python 服务的日志
* vector 采集 Docker 容器日志，当前仅采集 Python 服务日志；使用 OpenResty 转换日志格式以兼容 Seq
* prometheus 暴露部分服务指标，目前未支持 span-id 等链路信息，因为只是一个服务啊，但是 Python 服务是支持 trace-id 的

这些可选服务可根据实际需求决定是否启用。

### 核心服务

* server Python 后端服务
* frontend Web 管理界面（使用 Vite + React + Bun）

## 注意事项

**媒体导入**：目前没有 UI 的控制，需要将需要导入的媒体放在 `MEDIA_IMPORT_SOURCE_DIR` 目录中，然后手动触发导入操作（post /api/v1/admin/medias/imports）

导入失败的媒体将留在 `MEDIA_IMPORT_PENDING_DIR` 目录中，需要管理员手动处理：数据库等查询失败原因、删除 MQ 中的死信、从目录中移除等操作

web 的 `/web/tasks` 页面可以看到导入进度

目前媒体导入期间服务发生重启, 会因为分布式锁, 会锁死1小时左右, 可以手动进入 redis 删除, todo: 后面优化一下 (其实目前其实不需要这个锁)


* 后端使用 VGG 与 ResNet 两种模型计算图像特征（用于图片与视频相似度计算）⚠️ 模型总计约 1GB，需缓存，否则每次启动均需重新下载。
* 容器中 FFmpeg 为隐式依赖，由 scenedetect 库自动下载。
* 媒体导入线程在崩溃后不会自动重启，需人工手动触发重启，有 http 接口支持。
* 特征计算当前均使用 CPU，如需启用 GPU，需修改相应代码。
* 视频相似度依赖关键帧的特征融合（VGG + ResNet）：
    * 使用 scenedetect 执行场景检测以提取关键帧（非常耗时）
    * 若帧数不足，会按平均时间补帧
    * 帧数设有上限（默认最多 100 帧）
    * 帧采集对于相似度是非常重要的，非常值得优化，后续的向量融合也是
    * ⚠️ scenedetect 场景检测为性能瓶颈，非常非常耗时，是视频处理中的优化重点
* 当前服务仅开放 HTTP 接口，gRPC 接口尚未完成，后续计划配合 iOS 客户端实现。


## License

The License is [MIT](./LICENSE).
