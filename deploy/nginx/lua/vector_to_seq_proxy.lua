local cjson = require "cjson"

-- 设置 cjson 不允许对循环引用进行编码，防止潜在的崩溃
cjson.encode_sparse_array(true) -- 对稀疏数组进行编码，而不是将其视为对象
cjson.decode_max_depth(100)    -- 限制 JSON 解析的嵌套深度，防止堆栈溢出攻击

ngx.req.read_body()  -- 必须调用，否则无法获取
local body_data = ngx.req.get_body_data()

if not body_data then
    local body_file = ngx.req.get_body_file()
    if body_file then
        local file = io.open(body_file, "rb")
        if file then
            body_data = file:read("*all")
            file:close()
        end
    end
end

-- 1. 检查请求体是否存在
if not body_data or #body_data == 0 then
    ngx.log(ngx.ERR, "Request body is empty or missing.")
    return ngx.exit(ngx.HTTP_BAD_REQUEST) -- 400 Bad Request
end

local json_array, err = cjson.decode(body_data)

-- 2. 检查 JSON 解析是否成功
if not json_array then
    ngx.log(ngx.ERR, "Failed to decode JSON body: ", err or "unknown error")
    return ngx.exit(ngx.HTTP_BAD_REQUEST) -- 400 Bad Request
end

-- 3. 检查解析结果是否为表（Lua 中 JSON 数组对应表）
if type(json_array) ~= "table" or #json_array == 0 then
    ngx.log(ngx.ERR, "Request body is not a valid non-empty JSON array.")
    return ngx.exit(ngx.HTTP_BAD_REQUEST) -- 400 Bad Request
end

local wrapped = {
    Events = json_array
}

local new_body_data, encode_err = cjson.encode(wrapped)

if not new_body_data then
    ngx.log(ngx.ERR, "Failed to encode wrapped body: ", encode_err or "unknown error")
    return ngx.exit(ngx.HTTP_INTERNAL_SERVER_ERROR) -- 500 Internal Server Error
end

-- 设置新的请求体
ngx.req.set_body_data(new_body_data)

-- 更新 Content-Length 头
ngx.req.set_header("Content-Type", "application/json")
ngx.req.set_header("Content-Length", #new_body_data)

ngx.log(ngx.INFO, "Successfully transformed request body. New body: ", new_body_data)
