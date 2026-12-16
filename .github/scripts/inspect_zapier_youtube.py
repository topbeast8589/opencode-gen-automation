#!/usr/bin/env python3
"""Inspect all YouTube tool parameters exposed by the configured Zapier MCP server."""

import json
import os
import sys
import urllib.error
import urllib.request

MCP_URL = "https://mcp.zapier.com/api/v1/connect"


def parse_mcp_response(raw_bytes: bytes, content_type: str) -> list[dict]:
    text = raw_bytes.decode("utf-8", errors="replace").strip()
    if not text:
        return []
    if "text/event-stream" in content_type.lower():
        messages = []
        data_lines = []
        for line in text.splitlines():
            if line.startswith("data:"):
                data_lines.append(line[5:].lstrip())
            elif line == "" and data_lines:
                payload = "\n".join(data_lines).strip()
                data_lines.clear()
                if payload and payload != "[DONE]":
                    messages.append(json.loads(payload))
        if data_lines:
            payload = "\n".join(data_lines).strip()
            if payload and payload != "[DONE]":
                messages.append(json.loads(payload))
        return messages
    parsed = json.loads(text)
    return parsed if isinstance(parsed, list) else [parsed]


def rpc_post(
    token: str,
    payload: dict,
    session_id: str | None = None,
) -> tuple[list[dict], str | None]:
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }
    if session_id:
        headers["Mcp-Session-Id"] = session_id

    req = urllib.request.Request(
        MCP_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            new_session_id = resp.headers.get("Mcp-Session-Id") or resp.headers.get("mcp-session-id")
            content_type = resp.headers.get("Content-Type", "")
            body = resp.read()
            return parse_mcp_response(body, content_type), new_session_id or session_id
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code} on {payload.get('method')}: {err_body}") from exc


def rpc_call(token: str, req_id: int, method: str, params: dict, session_id: str | None) -> tuple[dict, str | None]:
    messages, session_id = rpc_post(
        token,
        {"jsonrpc": "2.0", "id": req_id, "method": method, "params": params},
        session_id=session_id,
    )
    for msg in messages:
        if msg.get("id") == req_id:
            if "error" in msg:
                raise RuntimeError(f"MCP error on {method}: {json.dumps(msg['error'])}")
            return msg.get("result", {}), session_id
    raise RuntimeError(f"Missing JSON-RPC response for id={req_id} ({method}): {messages}")


def main() -> int:
    token = os.environ.get("ZAPIER_MCP_TOKEN", "").strip()
    if not token:
        print("ERROR: ZAPIER_MCP_TOKEN is not set.", file=sys.stderr)
        return 1

    init_result, session_id = rpc_call(
        token,
        1,
        "initialize",
        {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "inspect-zapier-youtube", "version": "1.0.0"},
        },
        None,
    )
    print("=== MCP initialize ===")
    print(json.dumps(init_result, indent=2))

    # Send initialized notification (best-effort)
    try:
        rpc_post(token, {"jsonrpc": "2.0", "method": "notifications/initialized"}, session_id=session_id)
    except Exception as exc:
        print(f"Note: notifications/initialized returned: {exc}")

    # List all tools (handle cursor pagination if present)
    all_tools = []
    cursor = None
    req_id = 2
    while True:
        params = {"cursor": cursor} if cursor else {}
        result, session_id = rpc_call(token, req_id, "tools/list", params, session_id)
        req_id += 1
        all_tools.extend(result.get("tools", []))
        cursor = result.get("nextCursor")
        if not cursor:
            break

    print(f"\n=== All exposed Zapier MCP tool names ({len(all_tools)}) ===")
    for t in all_tools:
        print(f"- {t.get('name')}")

    youtube_tools = [
        t
        for t in all_tools
        if "youtube" in (t.get("name") or "").lower()
        or "youtube" in (t.get("description") or "").lower()
    ]
    print(f"\n=== YouTube tools full schemas ({len(youtube_tools)}) ===")
    print(json.dumps(youtube_tools, indent=2))

    # If Zapier exposes meta-tools, also query them for YouTube upload action details
    tool_names = {t.get("name") for t in all_tools}
    if "discover_zapier_actions" in tool_names:
        res, session_id = rpc_call(
            token, req_id, "tools/call", {"name": "discover_zapier_actions", "arguments": {"app": "YouTube"}}, session_id
        )
        req_id += 1
        print("\n=== discover_zapier_actions(app='YouTube') ===")
        print(json.dumps(res, indent=2))

    if "inspect_zapier_actions" in tool_names:
        res, session_id = rpc_call(
            token,
            req_id,
            "tools/call",
            {"name": "inspect_zapier_actions", "arguments": {"tool_name": "youtube_upload_video"}},
            session_id,
        )
        print("\n=== inspect_zapier_actions(tool_name='youtube_upload_video') ===")
        print(json.dumps(res, indent=2))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
