#!/usr/bin/env python3
"""Minimal JSON-RPC client for the VideoFlow remote HTTP MCP endpoint.

Docs: https://videoflow.cc/zh/developers
Endpoint: https://videoflow.cc/api/mcp
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.request
from typing import Any

MCP_ENDPOINT = "https://videoflow.cc/api/mcp"


def call_mcp_tool(api_key: str, name: str, arguments: dict[str, Any], req_id: int = 1) -> dict[str, Any]:
    payload = {
        "jsonrpc": "2.0",
        "id": req_id,
        "method": "tools/call",
        "params": {
            "name": name,
            "arguments": arguments,
        },
    }
    req = urllib.request.Request(
        MCP_ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser(description="Call VideoFlow remote HTTP MCP tools.")
    parser.add_argument("--quota-only", action="store_true", help="Only query remaining quota seconds.")
    parser.add_argument("--url", type=str, default=None, help="Public video share URL to analyze.")
    parser.add_argument("--poll-seconds", type=int, default=5, help="Polling interval while waiting for completion.")
    parser.add_argument("--max-polls", type=int, default=24, help="Maximum polling attempts.")
    args = parser.parse_args()

    api_key = os.environ.get("VIDEOFLOW_API_KEY", "").strip()
    if not api_key:
        print("Error: set VIDEOFLOW_API_KEY in your environment.", file=sys.stderr)
        sys.exit(1)

    quota = call_mcp_tool(api_key, "get_quota", {}, req_id=1)
    print("Quota:", json.dumps(quota, ensure_ascii=False, indent=2))

    if args.quota_only or not args.url:
        return

    created = call_mcp_tool(api_key, "analyze_video", {"url": args.url}, req_id=2)
    print("Created:", json.dumps(created, ensure_ascii=False, indent=2))

    job_id = (
        created.get("result", {}).get("structuredContent", {}).get("id")
        or created.get("result", {}).get("id")
    )
    if not job_id:
        return

    for i in range(args.max_polls):
        time.sleep(args.poll_seconds)
        status = call_mcp_tool(api_key, "get_analysis", {"id": job_id}, req_id=3 + i)
        raw = json.dumps(status, ensure_ascii=False)
        if '"done"' in raw or '"completed"' in raw or '"failed"' in raw:
            print("Final:", json.dumps(status, ensure_ascii=False, indent=2))
            return
        print(f"Poll {i + 1}/{args.max_polls}: still running...")


if __name__ == "__main__":
    main()
