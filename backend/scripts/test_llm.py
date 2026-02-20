#!/usr/bin/env python3
"""
测试 NVIDIA NIM LLM 调用是否正常。
用法（在 backend 目录）：
  poetry run python scripts/test_llm.py
  poetry run python scripts/test_llm.py --model kimi-2.5
从 .env 读取 LLM_API_KEY、LLM_BASE_URL、LLM_MODEL；可通过 --model 覆盖。
"""
import argparse
import sys

import httpx


def main() -> int:
    parser = argparse.ArgumentParser(description="Test NVIDIA NIM LLM call")
    parser.add_argument("--model", type=str, help="Override LLM_MODEL (e.g. GLM5, kimi-2.5, QWEN3.5, GLM4.7)")
    args = parser.parse_args()

    import os
    backend_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.chdir(backend_root)
    sys.path.insert(0, backend_root)

    # 手动加载 .env 到 os.environ（保证脚本任意位置运行都能读到）
    env_path = os.path.join(backend_root, ".env")
    if os.path.isfile(env_path):
        with open(env_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    os.environ[k.strip()] = v.strip().strip('"').strip("'")

    from src.config import get_settings

    settings = get_settings()
    if args.model:
        settings.llm_model = args.model
    model_id = settings.get_llm_model_id()
    base_url = (settings.llm_base_url or "https://integrate.api.nvidia.com/v1").rstrip("/")
    api_key = settings.llm_api_key

    if not api_key:
        print("错误：未配置 LLM_API_KEY。请在 backend/.env 中设置，或复制 .env.example 后填写。")
        return 1

    url = f"{base_url}/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    body = {
        "model": model_id,
        "messages": [
            {"role": "user", "content": "用一句话介绍你自己（模型名称即可）。"},
        ],
        "max_tokens": 128,
    }

    print(f"请求: POST {url}")
    print(f"模型: {model_id} (LLM_MODEL={settings.llm_model})")
    print("...")

    try:
        with httpx.Client(timeout=30.0) as client:
            resp = client.post(url, json=body, headers=headers)
        resp.raise_for_status()
        data = resp.json()
        content = (data.get("choices") or [{}])[0].get("message", {}).get("content", "")
        print("成功。回复:")
        print(content or "(空)")
        return 0
    except httpx.HTTPStatusError as e:
        print(f"HTTP 错误: {e.response.status_code}")
        print(e.response.text[:500])
        return 1
    except Exception as e:
        print(f"错误: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
