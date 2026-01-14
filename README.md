# DeepSeek API 调用脚本

这是一个用于调用 DeepSeek API 的 Python 脚本，支持读取 JSON 或 Markdown 文件，并将 API 响应保存为 JSON 格式。

## 功能特性

- ✅ 支持读取 JSON 和 Markdown 文件
- ✅ 自动解析文件格式
- ✅ 调用 DeepSeek Chat API
- ✅ 保存响应结果为 JSON
- ✅ 支持自定义提示词
- ✅ 支持模型参数配置（temperature, max_tokens 等）

## 安装依赖

```bash
pip install -r requirements.txt
```

## 配置 API Key

### 方法 1: 环境变量（推荐）

```bash
export DEEPSEEK_API_KEY="your_api_key_here"
```

### 方法 2: 命令行参数

```bash
python deepseek_api_call.py -i input.md -o output.json -k your_api_key_here
```

## 使用方法

### 基本用法

```bash
# 处理 Markdown 文件
python deepseek_api_call.py -i document.md -o response.json

# 处理 JSON 文件
python deepseek_api_call.py -i data.json -o result.json
```

### 高级用法

```bash
# 添加自定义提示词
python deepseek_api_call.py -i input.md -o output.json -p "请分析以下文档并总结要点："

# 指定模型参数
python deepseek_api_call.py -i input.json -o output.json -t 0.7 --max-tokens 2000

# 使用不同的模型
python deepseek_api_call.py -i input.md -o output.json -m deepseek-chat
```

## 命令行参数

| 参数 | 简写 | 说明 | 必需 |
|------|------|------|------|
| `--input` | `-i` | 输入文件路径（JSON 或 Markdown） | 是 |
| `--output` | `-o` | 输出 JSON 文件路径 | 是 |
| `--api-key` | `-k` | DeepSeek API 密钥 | 否* |
| `--prompt` | `-p` | 自定义提示词 | 否 |
| `--model` | `-m` | 模型名称（默认: deepseek-chat） | 否 |
| `--temperature` | `-t` | 温度参数（0-2） | 否 |
| `--max-tokens` | | 最大生成 token 数 | 否 |
| `--base-url` | | API 基础地址 | 否 |
| `--no-pretty` | | 不格式化输出 JSON | 否 |

*如果设置了 `DEEPSEEK_API_KEY` 环境变量则不需要

## 示例

### 示例 1: 分析 Markdown 文档

```bash
python deepseek_api_call.py \
  -i article.md \
  -o analysis.json \
  -p "请分析这篇文章的主要观点："
```

### 示例 2: 处理 JSON 数据

```bash
python deepseek_api_call.py \
  -i data.json \
  -o processed.json \
  -p "请解释这些数据的含义："
```

### 示例 3: 自定义模型参数

```bash
python deepseek_api_call.py \
  -i input.md \
  -o output.json \
  -m deepseek-chat \
  -t 0.5 \
  --max-tokens 1500
```

## 输出格式

输出的 JSON 文件包含完整的 API 响应，格式如下：

```json
{
  "id": "chatcmpl-xxx",
  "object": "chat.completion",
  "created": 1234567890,
  "model": "deepseek-chat",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "模型的回答内容..."
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 100,
    "completion_tokens": 200,
    "total_tokens": 300
  }
}
```

## 在 Linux 上使用

1. 给脚本添加执行权限：

```bash
chmod +x deepseek_api_call.py
```

2. 直接运行：

```bash
./deepseek_api_call.py -i input.md -o output.json
```

## 故障排除

### 错误: "API key is required"

确保设置了环境变量或通过 `-k` 参数提供 API key。

### 错误: "File not found"

检查输入文件路径是否正确。

### 错误: "API request failed"

检查网络连接和 API key 是否有效。

## 许可证

MIT
