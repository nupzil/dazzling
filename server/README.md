# Dazzling-server

本项目为 Python 后端服务，提供媒体处理相关的 API。

## 功能概览

- 支持使用 **phash**、**vgg**、**resnet** 等特征查询相似媒体
- 支持基于上述特征计算相似媒体集合（图结构）

## 启动依赖

依赖以下服务（请确保运行环境中已启动）：

- PostgreSQL
- Redis
- RabbitMQ
- OpenResty
- MinIO

启动参数较多，详见：

- `.env` 文件
- `./infrastructure/config/schema.py`

⚠️ **注意：当前仅支持 HTTP 接口，gRPC 接口尚未开放。**

---

## 项目启动

* **开发启动：** 日常开发，直接运行 `pixi run start` 就行, 需要注意 `.env` 文件中的参数是否正确。
* **生产部署（Docker）：** 生产环境我们是用 Docker。具体配置看这个文件：`../deploy/docker-compose.yaml`

## 注意事项：

1. 需要保证程序中使用的目录都是在同一个磁盘上（内部使用了 rename 操作不能跨磁盘）
2. 系统与数据库都使用 `UTC` 时间，都需要使用 `shared/utils/timezone.py` 中的方法

### 启动配置说明

* **开发环境**：通过 .env 文件加载变量
* **生产环境**：环境变量通过容器注入

启动模式由环境变量 `RUN_ENV` 决定：

* 本地开发未显式设置时默认为 `development`
* 在 Docker 部署中通过 `docker-compose.yaml` 设置

### 数据库迁移流程

* **新建迁移脚本：** 运行 `pixi run autogenerate`
* **执行迁移脚本：** 运行 `pixi run upgrade`

`alembic`（迁移工具）会用 `configure.py`，所以它能读到正确的环境变量。

## 异常处理约定

### 业务错误（如用户操作错误）

* 应该抛定义在 shared 层里的 Problem 异常（自定义异常类）。
* 接口层会抓到这些异常，把它们转成对应的错误响应（比如 404 Not Found）和上面的 JSON 结构。

### 非业务错误（如代码错误、服务崩溃）

* 抛出普通的 Python 异常即可。
* 接口层抓到后，会转成服务内部错误（500 Internal Server Error）响应。

## 项目架构（类 DDD 风格）

项目是按领域驱动设计（DDD）的思路来组织的，分层说明如下：

- **Core**: 项目启动协调入口。
- **Domain (领域层)**: 项目最核心的部分。这里放业务规则、实体、值对象、领域服务。
- **Application (应用层)**: 协调层。定义“命令”、“查询”、应用的 DTO 和应用服务（组合领域逻辑）。
- **Infrastructure (基础设施层)**: 支撑层。包含怎么存数据（仓库实现）、数据库模型、调第三方接口等。
- **Interfaces (接口层)**: 对接外部的地方。比如 API 控制器（处理 HTTP 请求）、消息适配器等。
- **Shared (共享层)**: 放那些各个层都可能用到，但本身没啥逻辑的东西，比如各种常量、枚举、全局工具等。

### 项目目录长这样

```text
├── LICENSE
├── README.md
├── alembic.ini
├── application      👉 应用层在这
├── docker           👉 部署相关的 Docker 文件
├── domain           👉 核心的领域层（最重要）
├── infrastructure   👉 基础设施层
├── interfaces       👉 接口层（控制器等）
├── migrations       👉 数据库迁移脚本
├── pixi.lock        👉 Pixi 依赖锁定
├── pyproject.toml   👉 Pixi 依赖定义
├── scripts          👉 一些辅助脚本
└── shared           👉 共享层
```



