# Changelog

All notable changes to this project will be documented in this file.

## [0.1.0] - 2026-12-20

### Added
- Installable `po-validator` package: `pip install .` provides the
  `po-validate` command (`po-validate examples/sample_po.json`).
- Dependency-free MCP server (`server/po_mcp_server.py`) exposing a
  `validate_po` tool over stdio JSON-RPC, so Qoder, Claude Code and other
  MCP clients can validate extracted purchase orders without shelling out.
- Tests for the MCP server (`tests/test_mcp_server.py`), covering
  `initialize`, `tools/list` and a `validate_po` call on the sample PO.
- CI now installs the package, runs `po-validate` on the sample PO, and
  smoke-tests the MCP server.

### Changed
- README now documents installation, the `po-validate` command, and the
  MCP server configuration.
