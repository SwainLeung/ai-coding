# Verification Adapters

A3 adds a generic adapter contract. The core never hardcodes Playwright, a browser, a cloud service or another repository.

## Adapter JSON

```json
{
  "id": "unit-tests",
  "kind": "command",
  "command": ["python", "-m", "unittest", "discover", "-s", "tests"],
  "timeout_seconds": 120,
  "checks": [
    {"type": "exit_code", "expected": 0},
    {"type": "file_exists", "path": "reports/test-result.json"},
    {"type": "json_all_true", "path": "reports/test-result.json", "key": "checks"}
  ]
}
```

Supported check types:

- `exit_code`
- `stdout_contains` / `stderr_contains`
- `file_exists`
- `json_equals` / `json_truthy` / `json_all_true`

Optional `compare_report` reads a before/after JSON and blocks on `regressed` / `missing` / `blocked`.

## Run

```powershell
python scripts\verify_adapter.py --adapter path\to\adapter.json --root . --out reports\verification\unit-tests
```

Output:

- `reports\verification\unit-tests\VERIFICATION.json`
- `verify.stdout.txt`, `verify.stderr.txt`
- artifact hashes

`VERIFICATION.json` supplies the fields consumed by the change policy:

```text
status
checks
runtime_errors
compare_status
```

## Project adapters

| Project type | Example adapter command |
|---|---|
| Python library | `python -m pytest` / unittest / import smoke |
| Web frontend | project command wrapping Playwright/e2e/screenshot compare |
| Service | health check command / HTTP smoke wrapper |
| Deployment | version/readback/health check script |

The adapter is intentionally a command boundary: the project owns its verification tool, while vibe-delivery owns evidence semantics and hash binding.
