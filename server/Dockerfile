FROM debian:bookworm-slim AS builder

# 安装基本工具
RUN sed -i 's/deb.debian.org/mirrors.aliyun.com/g' /etc/apt/sources.list.d/debian.sources && \
    apt-get update && apt-get install -y \
    curl git bash build-essential \
    && rm -rf /var/lib/apt/lists/*

# 安装 Pixi
RUN curl -fsSL https://pixi.sh/install.sh | bash -s -- -y

# 设置环境变量让 pixi 命令可以使用
ENV PATH="/root/.pixi/bin:$PATH"

WORKDIR /app

COPY pixi.lock pyproject.toml ./

# 安装依赖
RUN pixi install --locked

FROM debian:bookworm-slim AS final

RUN sed -i 's/deb.debian.org/mirrors.aliyun.com/g' /etc/apt/sources.list.d/debian.sources && \
    apt-get update && apt-get install -y \
    libssl-dev libffi-dev \
    && rm -rf /var/lib/apt/lists/*

# 后面没有使用到 pixi 命令了就无需这个
#COPY --from=builder /root/.pixi /root/.pixi
#ENV PATH="/root/.pixi/bin:$PATH"

# 只要虚拟环境中的内容
COPY --from=builder /app/.pixi/envs/default /app/.pixi/envs/default
ENV PATH="/app/.pixi/envs/default/bin:$PATH"

# 删除全部的临时文件
RUN rm -rf /tmp/*

WORKDIR /app

COPY . .

# 让代码生成的 grpc 代码成为 python 包
ENV PYTHONPATH="/app/genproto"

CMD ["python", "-m", "interfaces.main"]

