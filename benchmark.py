#!/usr/bin/env python3
"""Benchmark a local LLM via an OpenAI-compatible /chat/completions API.

Measures time to first token (TTFT) and generation speed using streaming,
and prints the result as JSON. Uses only the Python standard library.
"""

import argparse
import json
import time
import urllib.request


def peak_memory_mb():
    try:
        import resource

        # ru_maxrss is in kilobytes on Linux, bytes on macOS.
        import sys

        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        return round(rss / (1024 * 1024) if sys.platform == "darwin" else rss / 1024, 2)
    except Exception:
        return None


def benchmark(base_url, model, prompt, max_tokens, api_key, timeout):
    url = base_url.rstrip("/") + "/chat/completions"
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "stream": True,
        "stream_options": {"include_usage": True},
    }
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    request = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST"
    )

    start = time.perf_counter()
    first_token_at = None
    chunks = 0
    completion_tokens = None
    text_parts = []

    with urllib.request.urlopen(request, timeout=timeout) as response:
        for raw_line in response:
            line = raw_line.decode("utf-8", errors="ignore").strip()
            if not line.startswith("data:"):
                continue
            data = line[len("data:"):].strip()
            if data == "[DONE]":
                break
            try:
                event = json.loads(data)
            except json.JSONDecodeError:
                continue
            usage = event.get("usage") or {}
            if usage.get("completion_tokens") is not None:
                completion_tokens = usage["completion_tokens"]
            for choice in event.get("choices") or []:
                delta = choice.get("delta") or {}
                content = delta.get("content") or ""
                if content:
                    if first_token_at is None:
                        first_token_at = time.perf_counter()
                    chunks += 1
                    text_parts.append(content)

    end = time.perf_counter()
    total_seconds = end - start
    ttft_seconds = (first_token_at - start) if first_token_at else None
    generation_seconds = (end - first_token_at) if first_token_at else total_seconds
    tokens = completion_tokens if completion_tokens is not None else chunks
    tokens_per_second = tokens / generation_seconds if generation_seconds > 0 else None

    return {
        "model": model,
        "base_url": base_url,
        "time_to_first_token_seconds": round(ttft_seconds, 4) if ttft_seconds else None,
        "total_seconds": round(total_seconds, 4),
        "generation_seconds": round(generation_seconds, 4),
        "completion_tokens": tokens,
        "tokens_per_second": round(tokens_per_second, 2) if tokens_per_second else None,
        "peak_memory_mb": peak_memory_mb(),
        "output_chars": sum(len(part) for part in text_parts),
    }


def main():
    parser = argparse.ArgumentParser(description="Benchmark a local LLM (OpenAI-compatible API).")
    parser.add_argument("--base-url", default="http://localhost:8000/v1")
    parser.add_argument("--model", required=True)
    parser.add_argument("--prompt", default="Write a short paragraph about local language models.")
    parser.add_argument("--max-tokens", type=int, default=256)
    parser.add_argument("--api-key", default="")
    parser.add_argument("--timeout", type=float, default=120.0)
    args = parser.parse_args()
    result = benchmark(
        args.base_url, args.model, args.prompt, args.max_tokens, args.api_key, args.timeout
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
