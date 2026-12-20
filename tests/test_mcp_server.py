import json
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SERVER = ROOT / "server" / "po_mcp_server.py"
SAMPLE = json.loads((ROOT / "examples" / "sample_po.json").read_text(encoding="utf-8"))


def run_server(requests):
    """Send JSON-RPC requests (one per line) and return the response objects."""
    proc = subprocess.run(
        [sys.executable, str(SERVER)],
        input="\n".join(json.dumps(r) for r in requests),
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert proc.returncode == 0, proc.stderr
    return [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]


class TestMcpServer(unittest.TestCase):
    def test_initialize_and_list_tools(self):
        responses = run_server(
            [
                {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
                {"jsonrpc": "2.0", "method": "notifications/initialized"},
                {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
            ]
        )
        by_id = {r["id"]: r for r in responses}
        self.assertEqual(by_id[1]["result"]["serverInfo"]["name"], "po-validator")
        names = [t["name"] for t in by_id[2]["result"]["tools"]]
        self.assertIn("validate_po", names)

    def test_validate_po_on_sample(self):
        responses = run_server(
            [
                {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
                {
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "tools/call",
                    "params": {"name": "validate_po", "arguments": {"po": SAMPLE}},
                },
            ]
        )
        result = {r["id"]: r for r in responses}[2]["result"]
        self.assertFalse(result["isError"])
        self.assertIn("OK: PO PO-2026-0001", result["content"][0]["text"])

    def test_validate_po_reports_bad_math(self):
        bad = json.loads(json.dumps(SAMPLE))
        bad["line_items"][0]["amount"] = 9999.0
        responses = run_server(
            [
                {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
                {
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "tools/call",
                    "params": {"name": "validate_po", "arguments": {"po": bad}},
                },
            ]
        )
        result = {r["id"]: r for r in responses}[2]["result"]
        self.assertTrue(result["isError"])
        self.assertIn("FAIL", result["content"][0]["text"])


if __name__ == "__main__":
    unittest.main()
