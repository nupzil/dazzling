// 环境变量目前不能用（docker builder 阶段需要使用args传递，但是builder 期间不能访问其他docker容器，导致存在变量也没有用），只能暂时写死了，

// server-dev 路由使用本机网络，server 使用容器内网络，故 server-dev 两种环境通用， server 只能用于正式环境

const baseURL = process.env.API_PREFIX || "http://192.168.50.2:8080/server-dev"
const innerURL = process.env.INNER_API_PREFIX || "http://192.168.50.2:8080/server-dev"

export default {
  petstore: {
    output: {
      target: 'src/api/petstore.ts',
      schemasLanguage: "zod", // ✅ 用 zod 替代 ajv 生成器
      client: 'fetch',
      baseUrl: baseURL,
      hooks: {
        enabled: false,
      },
      mock: false,
      override: {
        validator: false,
        mutator: {
          path: './src/api/fetcher.ts',
          name: 'customFetcher'
        }
      }
    },
    input: {
      target: `${innerURL}/docs/openapi.json`,
    },
  },
};
