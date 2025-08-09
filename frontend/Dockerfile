FROM node:22-alpine AS builder

WORKDIR /app

# RUN corepack enable && corepack prepare pnpm@10.11.0 --activate
# COPY package.json pnpm-lock.yaml ./
# RUN pnpm install --frozen-lockfile
# COPY . .
# RUN pnpm run build

RUN apk add --no-cache curl bash && \
    curl -fsSL https://bun.sh/install | bash && \
    ln -s /root/.bun/bin/bun /usr/local/bin/bun

ENV PATH="/root/.bun/bin:${PATH}"

COPY package.json bun.lock ./

RUN bun install --frozen-lockfile --no-save

COPY . .

#ARG API_PREFIX
#ARG INNER_API_PREFIX
#
#ENV API_PREFIX=${API_PREFIX}
#ENV INNER_API_PREFIX=${INNER_API_PREFIX}

RUN bun run build

FROM nginx:1.29-alpine AS runner

COPY --from=builder /app/dist /usr/share/nginx/html

# 双重处理这里 copy docker-compose 再进行挂载
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
