# Contributing

Issues and pull requests are welcome.

- Skills are plain Markdown with YAML front matter (`name`, `description`).
  Keep each skill focused on one workflow, with rules an agent can follow
  without guessing.
- Tools must stay dependency-free (Python 3.9+ standard library) and ship
  with tests: `python3 -m unittest discover -s tests -v`.
- Never include real client data, credentials, or personal information in
  examples. Use clearly fictional names and numbers.
