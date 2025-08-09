#!/bin/bash

set -e;
set -euo pipefail;

function print_usage() {
  echo "Usage: $0 <language>"
  echo "Supported languages: python, swift, go"
  echo "Example: $0 python"
  exit 1
}

if [ $# -lt 1 ]; then
  print_usage
fi

TARGET_LANGUAGE="$1"
# 定义 Protobuf 源文件目录
PROTO_SOURCE_DIR=./apis
# 定义生成的 Python 代码输出目录
GEN_OUT_DIR=./genproto
# 定义 API 文档输出目录
API_DOC_OUT_DIR=./apiDocs
SWIFT_PROTOC_PLUGIN="/opt/homebrew/bin/protoc-gen-swift"
GRPC_SWIFT_PROTOC_PLUGIN="/opt/homebrew/bin/protoc-gen-grpc-swift-2"

DOC_FORMAT=html
DOC_EXTENSION=html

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

function generate_python_mssg() {
  local file_path="$2"

  doc_opt=$(resolve_doc_opt "$proto_file")
  echo ""
  echo "$file_path"
  echo ""
  echo "python -m grpc_tools.protoc \\"
  echo "    --proto_path=\"$PROTO_SOURCE_DIR\" \\"
  echo "    --python_out=\"$GEN_OUT_DIR\" \\"
  echo "    --pyi_out=\"$GEN_OUT_DIR\" \\"
  echo "    --doc_opt=$doc_opt \" "
  echo "    --doc_out=$API_DOC_OUT_DIR \" "
  echo "    \"$file_path\""

  cmd="python -m grpc_tools.protoc \
      --proto_path=\"$PROTO_SOURCE_DIR\" \
      --python_out=\"$GEN_OUT_DIR\" \
      --pyi_out=\"$GEN_OUT_DIR\" \
      --doc_opt=$doc_opt \
      --doc_out=$API_DOC_OUT_DIR \
      \"$file_path\""

  eval "$cmd" || {
    echo "Error: Failed to generate Protobuf message code for $file_path"
    exit 1
  }
}

function generate_python_grpc() {
  local file_path="$2"

  doc_opt=$(resolve_doc_opt "$proto_file" "html")
  echo ""
  echo "$file_path"
  echo ""
  echo "python -m grpc_tools.protoc \\"
  echo "    --proto_path=\"$PROTO_SOURCE_DIR\" \\"
  echo "    --python_out=\"$GEN_OUT_DIR\" \\"
  echo "    --pyi_out=\"$GEN_OUT_DIR\" \\"
  echo "    --grpc_python_out=$GEN_OUT_DIR \" \\"
  echo "    --doc_opt=$doc_opt \" \\"
  echo "    --doc_out=$API_DOC_OUT_DIR \" \\"
  echo "    \"$file_path\""

  cmd="python -m grpc_tools.protoc \
      --proto_path=$PROTO_SOURCE_DIR \
      --python_out=$GEN_OUT_DIR \
      --pyi_out=$GEN_OUT_DIR \
      --grpc_python_out=$GEN_OUT_DIR \
      --doc_opt=$doc_opt \
      --doc_out=$API_DOC_OUT_DIR \
      \"$file_path\""

  eval "$cmd" || {
    echo "Error: Failed to generate gRPC Python code for $file_path"
    exit 1
  }
}

function generate_swift_mssg() {
    local file_path="$2"

    echo ""
    echo "$file_path"
    echo ""
    echo "protoc \\"
    echo "    --plugin=protoc-gen-swift=$SWIFT_PROTOC_PLUGIN \" \\"
    echo "    --plugin=protoc-gen-grpc-swift=$GRPC_SWIFT_PROTOC_PLUGIN \" \\"
    echo "    --proto_path=\"$PROTO_SOURCE_DIR\" \\"
    echo "    --swift_out=\"$GEN_OUT_DIR\" \\"
    echo "    \"$file_path\""

    cmd="protoc \
        --plugin=protoc-gen-swift=$SWIFT_PROTOC_PLUGIN \
        --plugin=protoc-gen-grpc-swift=$GRPC_SWIFT_PROTOC_PLUGIN \
        --proto_path=\"$PROTO_SOURCE_DIR\" \
        --swift_out=\"$GEN_OUT_DIR\" \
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
      echo "    --grpc-swift_out=\"$GEN_OUT_DIR\" \\"
      echo "    \"$file_path\""

      cmd="protoc \
          --plugin=protoc-gen-swift=$SWIFT_PROTOC_PLUGIN \
          --plugin=protoc-gen-grpc-swift=$GRPC_SWIFT_PROTOC_PLUGIN \
          --proto_path=\"$PROTO_SOURCE_DIR\" \
          --swift_out=\"$GEN_OUT_DIR\" \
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
      if [ "$TARGET_LANGUAGE" == "swift" ]; then
          generate_swift_mssg "$service_name" "$proto_file"
      elif [ "$TARGET_LANGUAGE" == "python" ]; then
          generate_python_mssg "$service_name" "$proto_file"
      fi
    else
      if [ "$TARGET_LANGUAGE" == "swift" ]; then
          generate_swift_grpc "服务名-占位" "$proto_file"
      elif [ "$TARGET_LANGUAGE" == "python" ]; then
          generate_python_grpc "$service_name" "$proto_file"
      fi
    fi
}

# --- 脚本主逻辑 ---

if [ -z "$TARGET_LANGUAGE" ]; then
  print_usage
fi

if [ "$TARGET_LANGUAGE" == "swift" ]; then
    check_dependency "protoc-gen-swift"
    check_dependency "protoc-gen-grpc-swift-2"
elif [ "$TARGET_LANGUAGE" == "python" ]; then
    check_dependency "python3"
    check_dependency "protoc-gen-doc"
    python3 -c "import grpc_tools" 2>/dev/null || {
      echo "❌ Missing Python module: grpc_tools"
      exit 1
    }
else
  echo "❌ Unsupported target language: $TARGET_LANGUAGE"
  print_usage
fi

prepare_output_dir "$GEN_OUT_DIR"

prepare_output_dir "$API_DOC_OUT_DIR"

find "$PROTO_SOURCE_DIR" -name "*.proto" | while read -r proto_file; do
  filename=$(basename "$proto_file")
  # 检查文件名是否以 _service.proto 结尾
  if [[ "$filename" == *_service.proto ]]; then
     generate "service" "$proto_file"
  else
     generate "message" "$proto_file"
  fi
done




