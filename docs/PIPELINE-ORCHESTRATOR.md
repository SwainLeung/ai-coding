# Pipeline Orchestrator

`vibe-delivery` now has a host-level orchestration layer that is independent of every external project and repository. Plugins/commands stay capabilities; the orchestrator owns DAG order, sync/async execution, approval, cache, artifact references and run manifests.

## Plugin execution contract

New local-cli plugins declare:

```json
"execution": {
  "mode": "sync",
  "timeout_seconds": 60,
  "cacheable": true,
  "parallel_safe": true,
  "max_concurrency": 1,
  "mutates_workspace": false,
  "requires_approval": false,
  "evidence_contract": true
}
```

`sync` nodes run inline; `async` nodes run through a bounded thread pool. `cacheable` nodes reuse cached output only when plugin version/execution/argv/input content hashes match. Network URLs are not cached unless a node explicitly opts in with `cache_network: true`.

## Pipeline JSON

A node may be a local-cli plugin (`plugin` + `argv`) or a generic command node (`command` list):

```json
{
  "schema_version": "vibe-delivery-pipeline@1.0.0",
  "id": "verify-and-review",
  "stage": "verify",
  "max_concurrency": 2,
  "summary_chars": 1200,
  "nodes": [
    {"id": "local_render", "plugin": "demo-local", "argv": ["render", "--input", "input.txt", "--out", "out/render.html"], "outputs": ["out/render.html"]},
    {"id": "tests", "command": ["python", "-m", "unittest", "discover", "-s", "tests"], "mode": "async"},
    {"id": "audit", "command": ["python", "scripts/audit.py"], "mode": "async", "gate": {"block_on_status": ["fail"], "block_on_severity": ["critical", "high"]}},
    {"id": "summary", "command": ["python", "scripts/check_project.py"], "depends_on": ["tests", "audit"]}
  ]
}
```

## Run

```powershell
cd "D:\AI coding\vibe-delivery"
python scripts\pipeline_cli.py plugins
python scripts\pipeline_cli.py validate --pipeline path\to\pipeline.json
python scripts\pipeline_cli.py run --pipeline path\to\pipeline.json
```

Outputs:

- `reports/pipeline-runs/<run_id>/run.json` — node status, elapsed_ms, cache_hit, gate, compact summary, artifact refs/sha256, full-log refs
- `reports/pipeline-runs/<run_id>/logs/<node>.stdout.txt` and `.stderr.txt`
- `reports/pipeline-cache/<key>.json` — eligible local-file cache entries

The run manifest keeps only bounded summary/excerpt (default 1200 chars); full stdout/stderr remains on disk. Downstream Agents should read the summary and open an artifact only when needed.

## Safety

- Write/mutating nodes require explicit `--approve`.
- Failed or blocked dependencies mark downstream nodes `skipped`; the run becomes `blocked`.
- The orchestrator does not replace `PluginHost` lifecycle/trust/approval; it schedules capabilities across stages.
- No cross-repository import or path is required.
