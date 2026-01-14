#!/usr/bin/env python3
"""
通义千问 API 调用脚本
支持读取 JSON 或 Markdown 文件，调用通义千问 API，并保存结果
"""

import os
import sys
import json
import argparse
from pathlib import Path
from typing import Dict, Any, Optional
import requests


# ==================== 配置区域 ====================
# 在这里直接配置你的 API Key
DEFAULT_API_KEY = "sk-5364d7c0e0424965beecf6b677a3bfb4"  # 将此处替换为你的实际 API Key
DEFAULT_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
DEFAULT_MODEL = "qwen-plus"
# ================================================


class QwenAPIClient:
    """通义千问 API 客户端"""

    def __init__(self, api_key: Optional[str] = None, base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"):
        """
        初始化通义千问 API 客户端

        Args:
            api_key: API 密钥，优先级：参数 > 环境变量 > 默认配置
            base_url: API 基础地址
        """
        # 优先级：命令行参数 > 环境变量 > 程序内默认配置
        self.api_key = api_key or os.environ.get("QWEN_API_KEY") or DEFAULT_API_KEY
        if not self.api_key or self.api_key == "your_api_key_here":
            raise ValueError("API key is required. Please set DEFAULT_API_KEY in the script, use -k parameter, or set QWEN_API_KEY environment variable.")

        self.base_url = base_url.rstrip('/')
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

    def chat_completion(self, messages: list, model: str = None, **kwargs) -> Dict[str, Any]:
        """
        调用通义千问 Chat Completion API

        Args:
            messages: 消息列表，格式为 [{"role": "user", "content": "..."}]
            model: 模型名称
            **kwargs: 其他 API 参数（如 temperature, max_tokens 等）

        Returns:
            API 响应结果
        """
        if model is None:
            model = DEFAULT_MODEL

        url = f"{self.base_url}/chat/completions"

        payload = {
            "model": model,
            "messages": messages,
            **kwargs
        }

        try:
            response = requests.post(url, headers=self.headers, json=payload, timeout=120)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            error_msg = f"API request failed: {str(e)}"
            if hasattr(e.response, 'text'):
                error_msg += f"\nResponse: {e.response.text}"
            raise Exception(error_msg)


def read_input_file(file_path: str) -> str:
    """
    读取输入文件（JSON 或 Markdown）

    Args:
        file_path: 文件路径

    Returns:
        文件内容字符串
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()

    return content


def parse_input_content(content: str, file_path: str) -> str:
    """
    解析输入内容，支持 JSON 和 Markdown

    Args:
        content: 文件内容
        file_path: 文件路径（用于判断文件类型）

    Returns:
        处理后的文本内容
    """
    file_ext = Path(file_path).suffix.lower()

    if file_ext == '.json':
        try:
            # 尝试解析 JSON
            data = json.loads(content)
            # 如果是对象或数组，转换为格式化的字符串
            if isinstance(data, (dict, list)):
                return json.dumps(data, ensure_ascii=False, indent=2)
            return str(data)
        except json.JSONDecodeError as e:
            print(f"Warning: Failed to parse JSON file: {e}", file=sys.stderr)
            return content

    elif file_ext in ['.md', '.markdown']:
        # Markdown 直接返回内容
        return content

    else:
        # 其他文件类型，尝试按 JSON 解析，失败则作为纯文本
        try:
            data = json.loads(content)
            if isinstance(data, (dict, list)):
                return json.dumps(data, ensure_ascii=False, indent=2)
            return str(data)
        except json.JSONDecodeError:
            return content


def save_response(response: Dict[str, Any], output_path: str, pretty: bool = True):
    """
    保存 API 响应到 JSON 文件

    Args:
        response: API 响应数据
        output_path: 输出文件路径
        pretty: 是否格式化 JSON
    """
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with open(output_file, 'w', encoding='utf-8') as f:
        if pretty:
            json.dump(response, f, ensure_ascii=False, indent=2)
        else:
            json.dump(response, f, ensure_ascii=False)

    print(f"Response saved to: {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description="调用通义千问 API 处理文档内容",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 使用环境变量中的 API key
  export QWEN_API_KEY="your_api_key"
  %(prog)s -i input.md -o output.json

  # 指定 API key
  %(prog)s -i input.json -o output.json -k your_api_key

  # 自定义提示词
  %(prog)s -i data.json -o result.json -p "请分析以下数据："

  # 指定模型参数
  %(prog)s -i doc.md -o response.json -m qwen-plus -t 0.7 --max-tokens 2000
        """
    )

    parser.add_argument('-i', '--input', required=True, help='输入文件路径（JSON 或 Markdown）')
    parser.add_argument('-o', '--output', required=True, help='输出 JSON 文件路径')
    parser.add_argument('-k', '--api-key', help='通义千问 API 密钥（也可通过 QWEN_API_KEY 环境变量设置）')
    parser.add_argument('-p', '--prompt', default='', help='自定义提示词（在文档内容之前）')
    parser.add_argument('-m', '--model', default=DEFAULT_MODEL, help=f'模型名称（默认: {DEFAULT_MODEL}）')
    parser.add_argument('-t', '--temperature', type=float, help='温度参数（0-2）')
    parser.add_argument('--max-tokens', type=int, help='最大生成 token 数')
    parser.add_argument('--base-url', default=DEFAULT_BASE_URL, help='API 基础地址')
    parser.add_argument('--no-pretty', action='store_true', help='不格式化输出 JSON')

    args = parser.parse_args()

    try:
        # 读取输入文件
        print(f"Reading input file: {args.input}")
        content = read_input_file(args.input)

        # 解析内容
        parsed_content = parse_input_content(content, args.input)

        # 构建消息
        user_message = args.prompt + "\n\n" + parsed_content if args.prompt else parsed_content
        messages = [
            {"role": "user", "content": user_message}
        ]

        # 初始化 API 客户端
        print(f"Initializing Qwen API client...")
        client = QwenAPIClient(api_key=args.api_key, base_url=args.base_url)

        # 调用 API
        print(f"Calling Qwen API (model: {args.model})...")
        api_params = {}
        if args.temperature is not None:
            api_params['temperature'] = args.temperature
        if args.max_tokens is not None:
            api_params['max_tokens'] = args.max_tokens

        response = client.chat_completion(messages=messages, model=args.model, **api_params)

        # 保存响应
        save_response(response, args.output, pretty=not args.no_pretty)

        # 显示响应内容摘要
        if 'choices' in response and len(response['choices']) > 0:
            content = response['choices'][0].get('message', {}).get('content', '')
            print(f"\nResponse preview:\n{'-' * 50}")
            print(content[:500] + ('...' if len(content) > 500 else ''))
            print('-' * 50)

        print("\nSuccess!")

    except Exception as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
