"""Minimal keyless Streamable HTTP MCP client for RegistryLens v2.0.0."""

import json
import os
import httpx

MCP_URL = "https://global-transit-authority.org/mcp"
TOOL_NAME = "rl_verify_counterparty"
TOOL_ARGS = json.loads('{"domain":"stripe.com","legal_name":"Stripe, Inc.","claimed_country":"US"}')


def parse_mcp_response(resp: httpx.Response) -> dict:
    resp.raise_for_status()
    text = resp.text.strip()
    for line in text.splitlines():
        if line.startswith("data: "):
            return json.loads(line[6:])
    return resp.json()


def main() -> None:
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }
    api_key = os.getenv("OPEN_AGENTS_API_KEY", "").strip()
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    with httpx.Client(timeout=30.0) as client:
        init_resp = client.post(
            MCP_URL,
            headers=headers,
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2025-03-26",
                    "capabilities": {},
                    "clientInfo": {"name": "registrylens-mcp-starter", "version": "2.0.0"},
                },
            },
        )
        parse_mcp_response(init_resp)
        session_id = init_resp.headers.get("Mcp-Session-Id")
        if session_id:
            headers["Mcp-Session-Id"] = session_id

        call_resp = client.post(
            MCP_URL,
            headers=headers,
            json={
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {"name": TOOL_NAME, "arguments": TOOL_ARGS},
            },
        )
        payload = parse_mcp_response(call_resp)

    content = payload.get("result", {}).get("content", [])
    if content and content[0].get("type") == "text":
        try:
            print(json.dumps(json.loads(content[0]["text"]), indent=2))
            return
        except json.JSONDecodeError:
            pass
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
