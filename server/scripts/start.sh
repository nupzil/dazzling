#!/bin/sh

set -e;

if [ "$RUN_ENV" = "production" ]; then
  echo "🚀 生产环境启动..."
  # 生产环境 Docker compose 会设置环境变量
else
  echo "🔄 开发环境启动..."
  # 开发环境加载 .env 文件中的环境变量
  set -a && [ -f .env ] && . .env && set +a
fi


# 默认端口
APP_PORT=${APP_PORT:-8000}

#if [ -n "$POSTGRES_HOST" ] && [ -n "$POSTGRES_PORT" ]; then
#  echo "🔄 检查 PostgreSQL 是否就绪($POSTGRES_HOST:$POSTGRES_PORT)..."
#  until nc -z "$POSTGRES_HOST" "$POSTGRES_PORT"; do
#    echo "⏳ PostgreSQL 等待中..."
#    sleep 1
#  done
#  echo "✅ PostgreSQL 就绪"
#fi


#echo "运行数据库迁移..."
#
#alembic upgrade head

# 代码生成的 grpc 需要指定这个，不能指望 protoc 或者 grpc 方面修复
export PYTHONPATH=$(realpath ./genproto)

# 启动 Uvicorn
#exec uvicorn interfaces.main:app --host 0.0.0.0 --port "$APP_PORT"

exec python -m interfaces.main
