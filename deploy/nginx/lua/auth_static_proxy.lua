local hmac = require "resty.hmac"
local str = require "resty.string"

-- 读取环境变量作为密钥
local secret = os.getenv("SIGN_SECRET")
if not secret then
    ngx.log(ngx.ERR, "Missing SIGN_SECRET environment variable")
    return ngx.exit(500)
end

-- 获取请求参数
local args = ngx.req.get_uri_args()
local token = args.token
local expires = tonumber(args.expires)
local path = ngx.var.uri:gsub("^/assets/", "")

if not token or not expires or expires < ngx.time() then
  return ngx.exit(403)
end

-- 构建签名并验证
local payload = path .. ":" .. expires
local mac = hmac:new(secret, hmac.ALGOS.SHA256)
local digest = mac:final(payload, false)
local expected = str.to_hex(digest)

if token ~= expected then
  return ngx.exit(403)
end
