#!/usr/bin/env python3
"""Dependency-free MCP server for the PO validator (stdio, JSON-RPC 2.0).

Exposes one tool, ``validate_po``, which runs the same checks as
``tools/po_validator.py`` on a purchase-order JSON object (or a JSON file).

Run it directly, or point an MCP client at it:

    python3 server/po_mcp_server.py

Qoder / Claude Code MCP config (example):

    {
      "mcpServers": {
        "po-validator": {
          "command": "python3",
          "args": ["server/po_mcp_server.py"]
        }
      }
    }

No third-party dependencies; Python 3.9+. Protocol handled here is the
minimal MCP subset: ``initialize``, ``notifications/initialized``,
``tools/list``, ``tools/call`` and ``ping``.
"""

import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
from po_validator import validate  # noqa: E402

SERVER_INFO = {"name": "po-validator", "version": "0.1.0"}
PROTOCOL_VERSION = "2024-11-05"

TOOLS = [
    {
        "name": "validate_po",
        "description": (
            "Validate a purchase-order JSON object (or a JSON file) produced "
            "by the purchase-order-extraction skill: required fields, "
            "line-item math, subtotal/VAT/total consistency, and "
            "low-confidence fields."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "po": {"type": "object", "description": "Purchase-order JSON object."},
                "file": {"type": "string", "description": "Path to a PO JSON file."},
                "min_confidence": {"type": "number", "default": 0.9},
            },
        },
    }
]


def _result(result):
    return {"jsonrpc": "2.0", "result": result}


def _error(code, message, req_id):
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def _tool_result_text(text, is_error=False):
    return {
        "content": [{"type": "text", "text": text}],
        "isError": is_error,
    }


def handle_validate_po(args):
    po = args.get("po")
    if po is None and args.get("file"):
        try:
            po = json.loads(pathlib.Path(args["file"]).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            return _tool_result_text(f"FAIL: could not read PO file: {exc}", is_error=True)
    if not isinstance(po, dict):
        return _tool_result_text(
            "FAIL: provide a 'po' object or a 'file' path to a PO JSON file.",
            is_error=True,
        )
    errors, warnings = validate(po, min_confidence=float(args.get("min_confidence", 0.9)))
    lines = []
    for message in errors:
        lines.append(f"ERROR: {message}")
    for message in warnings:
        lines.append(f"WARNING: {message}")
    if errors:
        lines.append(f"FAIL: {len(errors)} error(s), {len(warnings)} warning(s)")
        return _tool_result_text("\n".join(lines), is_error=True)
    lines.append(
        f"OK: PO {po.get('po_number') or '(no number)'} is internally consistent "
        f"({len(warnings)} warning(s))"
    )
    return _tool_result_text("\n".join(lines))


def handle(request):
    method = request.get("method")
    req_id = request.get("id")
    params = request.get("params") or {}

    if method == "initialize":
        return _result(
            {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": SERVER_INFO,
            }
        )
    if method in ("notifications/initialized", "notifications/cancelled"):
        return None  # notification: no reply
    if method == "ping":
        return _result({})
    if method == "tools/list":
        return _result({"tools": TOOLS})
    if method == "tools/call":
        if params.get("name") != "validate_po":
            return _error(-32602, f"unknown tool: {params.get('name')}", req_id)
        return _result(handle_validate_po(params.get("arguments") or {}))
    if req_id is None:
        return None
    return _error(-32601, f"method not found: {method}", req_id)


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
        except json.JSONDecodeError:
            print(json.dumps(_error(-32700, "parse error", None)), flush=True)
            continue
        response = handle(request)
        if response is not None:
            if "id" in request:
                response["id"] = request["id"]
            print(json.dumps(response), flush=True)


if __name__ == "__main__":
    main()
