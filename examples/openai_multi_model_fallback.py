"""最小可用：OpenAI SDK 多模型主备自动降级（Fallback）模板。

运行前请设置环境变量：
  export OPENAI_BASE_URL="https://one.tianyuxuezhang.com/v1"
  export OPENAI_API_KEY="你的密钥"
"""

from __future__ import annotations

import os
import time
from typing import Iterable

from openai import APIConnectionError, APIStatusError, APITimeoutError, OpenAI

RETRYABLE_STATUS_CODES = {408, 429, 500, 502, 503, 504, 529}


def create_client() -> OpenAI:
    api_key = os.environ.get("OPENAI_API_KEY")
    base_url = os.environ.get("OPENAI_BASE_URL", "https://one.tianyuxuezhang.com/v1")
    if not api_key:
        raise RuntimeError("Missing OPENAI_API_KEY environment variable")
    return OpenAI(api_key=api_key, base_url=base_url, timeout=60.0, max_retries=0)


def chat_with_fallback(
    client: OpenAI,
    messages: list[dict[str, str]],
    models: Iterable[str],
) -> tuple[str, str]:
    last_err: Exception | None = None
    for idx, model in enumerate(models):
        try:
            resp = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.2,
            )
            content = resp.choices[0].message.content or ""
            return model, content
        except APIStatusError as exc:
            last_err = exc
            if exc.status_code not in RETRYABLE_STATUS_CODES:
                raise
        except (APIConnectionError, APITimeoutError) as exc:
            last_err = exc
        time.sleep(min(2.0**idx, 4.0))
    raise RuntimeError(f"All fallback models failed: {last_err}")


if __name__ == "__main__":
    client = create_client()
    model_used, reply = chat_with_fallback(
        client,
        messages=[{"role": "user", "content": "用三句话总结 HTTP 429 和 529 的区别。"}],
        models=["gemini-4-hydrogen", "gemini-3.8-flash", "deepseek-v4-pro"],
    )
    print(f"[{model_used}]\n{reply}")
