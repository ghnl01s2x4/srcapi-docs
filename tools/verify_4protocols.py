"""Non-streaming protocol smoke benchmark. Preview without a key using --dry-run.

Live runs require httpx and make four billable requests, once each. Pick models
available on your route. No response bodies or authentication values are logged.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from urllib.parse import urlsplit


def request_plan(args: argparse.Namespace) -> list[dict]:
    base = args.base_url.rstrip("/")
    url = urlsplit(base)
    if (url.scheme != "https" or not url.hostname or url.username is not None
            or url.path or url.query or url.fragment):
        raise ValueError("--base-url must be an HTTPS origin without credentials or path")
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", args.api_key_env):
        raise ValueError("--api-key-env must name an environment variable")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", args.gemini_model):
        raise ValueError("--gemini-model must be a model ID, not a path")

    prompt = "Reply with the single word OK."
    messages = [{"role": "user", "content": prompt}]
    key = "$" + args.api_key_env
    bearer = {"Authorization": f"Bearer {key}"}
    model = args.gemini_model
    specs = [
        ("chat", "/v1/chat/completions", bearer,
         {"model": args.openai_model, "messages": messages, "max_completion_tokens": 128}),
        ("responses", "/v1/responses", bearer,
         {"model": args.openai_model, "input": prompt, "max_output_tokens": 128, "store": False}),
        ("messages", "/v1/messages", {"x-api-key": key, "anthropic-version": "2023-06-01"},
         {"model": args.claude_model, "messages": messages, "max_tokens": 128}),
        ("gemini", f"/v1beta/models/{model}:generateContent", {"x-goog-api-key": key},
         {"contents": [{"role": "user", "parts": [{"text": prompt}]}],
          "generationConfig": {"maxOutputTokens": 128}}),
    ]
    return [
        {"protocol": name, "method": "POST", "url": base + path,
         "headers": {"Content-Type": "application/json", **headers}, "payload": body}
        for name, path, headers, body in specs
    ]


def has_output(protocol: str, data: dict) -> bool:
    """Require a native text result, not just a successful HTTP envelope."""
    try:
        if protocol == "chat":
            parts = [data["choices"][0]["message"]["content"]]
        elif protocol == "responses":
            parts = [part["text"] for item in data["output"] if item.get("type") == "message"
                     for part in item["content"] if part.get("type") == "output_text"]
        elif protocol == "messages":
            parts = [part["text"] for part in data["content"] if part.get("type") == "text"]
        else:
            parts = [part.get("text") for part in data["candidates"][0]["content"]["parts"]
                     if not part.get("thought")]
        return any(isinstance(text, str) and text.strip() for text in parts)
    except (KeyError, IndexError, TypeError, AttributeError):
        return False


def benchmark(requests: list[dict], env: str, key: str) -> list[dict]:
    import httpx

    results = []
    with httpx.Client(timeout=45, follow_redirects=False, trust_env=False) as client:
        for spec in requests:
            headers = {k: v.replace("$" + env, key) for k, v in spec["headers"].items()}
            result = {"protocol": spec["protocol"], "status": None, "valid_output": False}
            start = time.perf_counter()
            try:
                response = client.post(spec["url"], headers=headers, json=spec["payload"])
                result["status"] = response.status_code
                if response.is_success:
                    result["valid_output"] = has_output(spec["protocol"], response.json())
            except (httpx.HTTPError, ValueError) as exc:
                result["error"] = type(exc).__name__
            result["elapsed_ms"] = round((time.perf_counter() - start) * 1000, 1)
            results.append(result)
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="https://api.srcapi.top")
    parser.add_argument("--api-key-env", default="SRCAPI_API_KEY")
    parser.add_argument("--openai-model", default="gpt-4.1-mini")
    parser.add_argument("--claude-model", default="claude-sonnet-4-5")
    parser.add_argument("--gemini-model", default="gemini-2.5-flash")
    parser.add_argument("--dry-run", action="store_true", help="Print requests without reading a key")
    args = parser.parse_args(argv)
    try:
        requests = request_plan(args)
    except ValueError as exc:
        parser.error(str(exc))
    if args.dry_run:
        print(json.dumps({"dry_run": True, "requests": requests}, indent=2))
        return 0
    key = os.getenv(args.api_key_env, "").strip()
    if not key:
        parser.error(f"Set {args.api_key_env} for a live run, or use --dry-run")
    try:
        results = benchmark(requests, args.api_key_env, key)
    except ImportError:
        print("Install httpx for live requests.", file=sys.stderr)
        return 2
    print(json.dumps({"dry_run": False, "results": results}, indent=2))
    return 0 if all(r["valid_output"] for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
