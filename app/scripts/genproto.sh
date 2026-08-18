#!/bin/bash

set -e;
set -euo pipefail;

# 定义 Protobuf 源文件目录
PROTO_SOURCE_DIR=../server/apis
# 定义代码输出目录
#GEN_OUT_DIR=./Dazzling/Domain/Entities/genproto
GEN_OUT_DIR=./ProtoAPI/Sources/ProtoAPI/genproto
SWIFT_PROTOC_PLUGIN="/opt/homebrew/bin/protoc-gen-swift"
GRPC_SWIFT_PROTOC_PLUGIN="/opt/homebrew/bin/protoc-gen-grpc-swift-2"

# 检查目录是否存在，如果存在则清空并重建, 否则只创建新目录
function prepare_output_dir() {
  local dir_path="$1"
  echo "Preparing output directory: $dir_path"
  if [ -d "$dir_path" ]; then
    echo "  Removing existing directory: $dir_path"
    rm -rf "$dir_path" || { echo "Error: Failed to remove directory $dir_path"; exit 1; }
  fi
  mkdir -p "$dir_path" || { echo "Error: Failed to create directory $dir_path"; exit 1; }
  echo "  Directory ready: $dir_path"
}

function resolve_doc_opt() {
  local proto_path="$1"
  local base_dir="${PROTO_SOURCE_DIR%/}"  # 移除末尾斜杠

  # 去掉前缀路径
  local relative_path="${proto_path#$base_dir/}"

  # 替换 .proto 后缀为传入的后缀
  local doc_opt="$DOC_FORMAT,${relative_path%.proto}.$DOC_EXTENSION"

  echo "$doc_opt"
}

function check_dependency() {
    if ! command -v "$1" >/dev/null 2>&1; then
        echo "❌ Missing dependency: $1"
        echo "  Hint: You might need to install it and/or ensure it's in your system's PATH."
        exit 1
    fi
}

# --- 主要生成函数 ---


function generate_swift_mssg() {
    local file_path="$2"

    echo ""
    echo "$file_path"
    echo ""
    echo "protoc \\"
    echo "    --plugin=protoc-gen-swift=$SWIFT_PROTOC_PLUGIN \" \\"
    echo "    --plugin=protoc-gen-grpc-swift=$GRPC_SWIFT_PROTOC_PLUGIN \" \\"
    echo "    --swift_opt=Visibility=Public \\"
    echo "    --proto_path=\"$PROTO_SOURCE_DIR\" \\"
    echo "    --swift_out=\"$GEN_OUT_DIR\" \\"
    echo "    \"$file_path\""

    cmd="protoc \
        --plugin=protoc-gen-swift=$SWIFT_PROTOC_PLUGIN \
        --plugin=protoc-gen-grpc-swift=$GRPC_SWIFT_PROTOC_PLUGIN \
        --proto_path=\"$PROTO_SOURCE_DIR\" \
        --swift_out=\"$GEN_OUT_DIR\" \
        --swift_opt=Visibility=Public \
        \"$file_path\""

    eval "$cmd" || {
      echo "Error: Failed to generate Protobuf message code for $file_path"
      exit 1
    }
}

function generate_swift_grpc() {
    local file_path="$2"

      echo ""
      echo "$file_path"
      echo ""
      echo "protoc \\"
      echo "    --plugin=protoc-gen-swift=$SWIFT_PROTOC_PLUGIN \" \\"
      echo "    --plugin=protoc-gen-grpc-swift=$GRPC_SWIFT_PROTOC_PLUGIN \" \\"
      echo "    --proto_path=\"$PROTO_SOURCE_DIR\" \\"
      echo "    --swift_out=\"$GEN_OUT_DIR\" \\"
      echo "    --swift_opt=Visibility=Public \\"
      echo "    --grpc-swift_opt=Visibility=Public \\"
      echo "    --grpc-swift_out=\"$GEN_OUT_DIR\" \\"
      echo "    \"$file_path\""

      cmd="protoc \
          --plugin=protoc-gen-swift=$SWIFT_PROTOC_PLUGIN \
          --plugin=protoc-gen-grpc-swift=$GRPC_SWIFT_PROTOC_PLUGIN \
          --proto_path=\"$PROTO_SOURCE_DIR\" \
          --swift_out=\"$GEN_OUT_DIR\" \
          --swift_opt=Visibility=Public \
          --grpc-swift_opt=Visibility=Public \
          --grpc-swift_out=\"$GEN_OUT_DIR\" \
          \"$file_path\""

      eval "$cmd" || {
        echo "Error: Failed to generate Protobuf message code for $file_path"
        exit 1
      }
}

function generate() {
    local proto_type="$1"
    local proto_file="$2"
    local service_name="服务名-占位"

    if [ "$proto_type" == "message" ]; then
        generate_swift_mssg "$service_name" "$proto_file"
    else
        generate_swift_grpc "$service_name" "$proto_file"
    fi
}


# --- 脚本主逻辑 ---
check_dependency "protoc-gen-swift"
check_dependency "protoc-gen-grpc-swift-2"

prepare_output_dir "$GEN_OUT_DIR"

find "$PROTO_SOURCE_DIR" -name "*.proto" | while read -r proto_file; do
  filename=$(basename "$proto_file")
  # 检查文件名是否以 _service.proto 结尾
  if [[ "$filename" == *_service.proto ]]; then
     generate "service" "$proto_file"
  else
     generate "message" "$proto_file"
  fi
done





