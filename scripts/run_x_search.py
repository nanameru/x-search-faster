#!/usr/bin/env python3
"""Run Hermes Agent x_search_tool with a stricter evidence-first prompt."""

from __future__ import annotations

import argparse
import inspect
import json
import sys
from typing import Any


REQUIRED_OUTPUT = """
Return Markdown. For each X post result, include all of these fields:
- 投稿者: display name and @handle
- いいね数: numeric like count if available; otherwise 不明
- 投稿日: date/time if available; otherwise 不明
- 投稿本文: the visible post text, not just a summary
- 投稿URL: direct https://x.com/.../status/... URL
- 外部リンク: URLs inside the post body, or なし

Do not return only an overall summary. Prefer source posts with concrete URLs.
If a field is unavailable, write 不明 rather than omitting it.
"""


def build_prompt(args: argparse.Namespace) -> str:
    filters: list[str] = []
    if args.count:
        filters.append(f"Return up to {args.count} highly relevant posts.")
    if args.handle:
        handles = ", ".join(args.handle)
        filters.append(f"Prioritize or constrain to these X handles where relevant: {handles}.")
    if args.since:
        filters.append(f"Only include posts on or after {args.since} where possible.")
    if args.until:
        filters.append(f"Only include posts on or before {args.until} where possible.")
    if args.lang:
        filters.append(f"Prefer posts in language: {args.lang}.")

    filter_text = "\n".join(f"- {item}" for item in filters)
    if filter_text:
        filter_text = f"\nFilters:\n{filter_text}\n"

    return f"""Search X for this query:
{args.query}
{filter_text}
{REQUIRED_OUTPUT}
"""


def call_x_search(prompt: str, params: dict[str, Any]) -> str:
    from tools.x_search_tool import x_search_tool

    if not params:
        return x_search_tool(prompt)

    try:
        signature = inspect.signature(x_search_tool)
        names = list(signature.parameters)
        if "query" in signature.parameters:
            return x_search_tool(query=prompt, **params)
        if names:
            return x_search_tool(prompt, **params)
    except (TypeError, ValueError):
        pass

    fallback = prompt + "\nAdditional requested parameters:\n" + json.dumps(
        params, ensure_ascii=False, indent=2
    )
    return x_search_tool(fallback)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Call Hermes Agent tools.x_search_tool and print answer Markdown."
    )
    parser.add_argument("query", help="X search query or natural-language request.")
    parser.add_argument("--count", type=int, default=10, help="Requested result count.")
    parser.add_argument("--handle", action="append", help="X handle filter. Repeatable.")
    parser.add_argument("--since", help="Start date, for example 2026-05-01.")
    parser.add_argument("--until", help="End date, for example 2026-05-20.")
    parser.add_argument("--lang", help="Preferred language, for example ja or en.")
    parser.add_argument(
        "--params-json",
        default="{}",
        help="Experimental JSON object passed as x_search_tool keyword parameters when supported.",
    )
    parser.add_argument(
        "--raw-json",
        action="store_true",
        help="Print the raw JSON string returned by x_search_tool.",
    )
    parser.add_argument(
        "--prompt-only",
        action="store_true",
        help="Print the augmented prompt without calling x_search_tool.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    prompt = build_prompt(args)

    if args.prompt_only:
        print(prompt)
        return 0

    try:
        params = json.loads(args.params_json)
    except json.JSONDecodeError as exc:
        print(f"--params-json must be valid JSON: {exc}", file=sys.stderr)
        return 2

    if not isinstance(params, dict):
        print("--params-json must decode to a JSON object", file=sys.stderr)
        return 2

    result = call_x_search(prompt, params)
    if args.raw_json:
        print(result)
        return 0

    try:
        payload = json.loads(result)
    except json.JSONDecodeError:
        print(result)
        return 0

    answer = payload.get("answer")
    if answer:
        print(answer)
    else:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
