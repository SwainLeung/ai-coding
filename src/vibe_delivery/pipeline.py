# -*- coding: utf-8 -*-
"""Host-level DAG pipeline orchestrator for local command/plugin capabilities.

Plugins remain capabilities. This module owns scheduling, sync/async execution,
approval gates, content-hash caching, artifact references and run manifests.
It has no dependency on any external repository.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA = "vibe-delivery-pipeline@1.0.0"
DEFAULT_SUMMARY_CHARS = 1200
DEFAULT_TIMEOUT = 120


class PipelineError(RuntimeError):
    pass


@dataclass
class NodeResult:
    id: str
    kind: str
    status: str
    mode: str = "sync"
    elapsed_ms: int = 0
    returncode: int | None = None
    cache_hit: bool = False
    cache_key: str | None = None
    error: str | None = None
    gate: dict[str, Any] = field(default_factory=dict)
    summary: dict[str, Any] = field(default_factory=dict)
    artifacts: list[dict[str, Any]] = field(default_factory=list)
    stdout_ref: str | None = None
    stderr_ref: str | None = None
    stdout_excerpt: str = ""

    def as_dict(self) -> dict[str, Any]:
        return {
            "id": self.id, "kind": self.kind, "status": self.status, "mode": self.mode,
            "elapsed_ms": self.elapsed_ms, "returncode": self.returncode, "cache_hit": self.cache_hit,
            "cache_key": self.cache_key, "error": self.error, "gate": self.gate, "summary": self.summary,
            "artifacts": self.artifacts, "stdout_ref": self.stdout_ref, "stderr_ref": self.stderr_ref,
            "stdout_excerpt": self.stdout_excerpt,
        }


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def load_plugin_manifests(plugins_dir: Path) -> dict[str, dict[str, Any]]:
    manifests: dict[str, dict[str, Any]] = {}
    if not plugins_dir.is_dir():
        return manifests
    for directory in sorted(plugins_dir.iterdir()):
        path = directory / "plugin.json"
        if not directory.is_dir() or not path.is_file():
            continue
        manifest = read_json(path)
        manifest["_dir"] = str(directory)
        manifests[manifest["id"]] = manifest
    return manifests


def _node_manifest(node: dict[str, Any], plugins: dict[str, dict[str, Any]]) -> dict[str, Any] | None:
    plugin_id = node.get("plugin")
    return plugins.get(str(plugin_id)) if plugin_id else None


def _node_execution(node: dict[str, Any], manifest: dict[str, Any] | None) -> dict[str, Any]:
    if manifest is not None:
        execution = manifest.get("execution") if isinstance(manifest.get("execution"), dict) else {}
        return execution
    execution = node.get("execution") if isinstance(node.get("execution"), dict) else {}
    return execution


def _node_mode(node: dict[str, Any], manifest: dict[str, Any] | None) -> str:
    return str(node.get("mode") or _node_execution(node, manifest).get("mode") or "sync")


def _has_network_arg(tokens: list[str]) -> bool:
    return any(str(token).lower().startswith(("http://", "https://")) for token in tokens)


def validate_pipeline(pipeline: dict[str, Any], root: Path, plugins_dir: Path | None = None) -> list[str]:
    errors: list[str] = []
    root = root.resolve()
    plugins = load_plugin_manifests((plugins_dir or root / "plugins").resolve())
    nodes = pipeline.get("nodes")
    if not isinstance(nodes, list) or not nodes:
        return ["nodes_missing"]
    ids = [str(n.get("id") or "") for n in nodes if isinstance(n, dict)]
    if "" in ids or len(ids) != len(nodes):
        errors.append("node_id_missing")
    if len(set(ids)) != len(ids):
        errors.append("node_id_duplicate")
    known = set(ids)
    for node in nodes:
        if not isinstance(node, dict):
            errors.append("node_invalid")
            continue
        nid = str(node.get("id") or "")
        plugin_id = node.get("plugin")
        command = node.get("command")
        if plugin_id:
            manifest = plugins.get(str(plugin_id))
            if manifest is None:
                errors.append(f"plugin_missing:{nid}:{plugin_id}")
            else:
                cli = Path(manifest["_dir"]) / str(manifest.get("entry") or "cli.py")
                if not cli.is_file():
                    errors.append(f"entry_missing:{nid}:{cli}")
        elif not isinstance(command, list) or not command:
            errors.append(f"node_command_missing:{nid}")
        argv = node.get("argv")
        if argv is not None and not isinstance(argv, list):
            errors.append(f"argv_not_list:{nid}")
        for dep in node.get("depends_on") or []:
            if dep not in known:
                errors.append(f"dependency_unknown:{nid}:{dep}")
        manifest = plugins.get(str(plugin_id)) if plugin_id else None
        mode = _node_mode(node, manifest)
        if mode not in ("sync", "async"):
            errors.append(f"mode_invalid:{nid}:{mode}")
    graph = {str(n.get("id")): list(n.get("depends_on") or []) for n in nodes if isinstance(n, dict)}
    visiting, visited = set(), set()

    def visit(nid: str) -> None:
        if nid in visiting:
            errors.append(f"dependency_cycle:{nid}")
            return
        if nid in visited:
            return
        visiting.add(nid)
        for dep in graph.get(nid, []):
            if dep in graph:
                visit(dep)
        visiting.discard(nid)
        visited.add(nid)

    for nid in graph:
        visit(nid)
    return sorted(set(errors))


def _collect_input_hashes(tokens: list[str], root: Path, output_paths: set[Path]) -> list[str]:
    files: list[str] = []
    skip_next = False
    for token in tokens:
        if skip_next:
            skip_next = False
            continue
        if token in ("--out", "--output", "--out-dir", "-o"):
            skip_next = True
            continue
        if token.startswith(("--out=", "--output=", "--out-dir=")):
            continue
        try:
            raw = Path(token).expanduser()
            resolved = (root / raw).resolve() if not raw.is_absolute() else raw.resolve()
            if resolved in output_paths or any(out.parent == resolved for out in output_paths):
                continue
            if resolved.is_file():
                files.append(f"{token}:{_sha(resolved)}")
            elif resolved.is_dir():
                digest = hashlib.sha256()
                for child in sorted(path for path in resolved.rglob("*") if path.is_file()):
                    digest.update(child.relative_to(resolved).as_posix().encode("utf-8"))
                    digest.update(_sha(child).encode("ascii"))
                files.append(f"dir:{token}:{digest.hexdigest()}")
        except OSError:
            pass
    return sorted(files)


def _cache_key(node: dict[str, Any], manifest: dict[str, Any] | None, root: Path) -> str:
    argv = [str(token) for token in (node.get("argv") or [])]
    command = [str(token) for token in (node.get("command") or [])]
    output_paths = {(root / str(item)).resolve() for item in (node.get("outputs") or [])}
    payload: dict[str, Any] = {
        "plugin": manifest.get("id") if manifest else None,
        "version": manifest.get("version") if manifest else None,
        "execution": _node_execution(node, manifest),
        "argv": argv, "command": command,
        "input_files": _collect_input_hashes(argv + command, root, output_paths),
    }
    return hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


def _compact_summary(parsed: Any, stdout: str, limit: int) -> tuple[dict[str, Any], str]:
    if isinstance(parsed, dict):
        allowed = ("ok", "status", "decision", "overall_score", "scores", "findings", "summary", "gates", "error", "verdict")
        summary = {key: parsed[key] for key in allowed if key in parsed}
        findings = summary.get("findings")
        if isinstance(findings, list) and len(findings) > 12:
            summary["findings"] = findings[:12]
            summary["findings_truncated"] = len(findings) - 12
        excerpt = json.dumps(summary, ensure_ascii=False, sort_keys=True)
    else:
        summary = {"text": stdout[:limit]}
        excerpt = stdout[:limit]
    return summary, excerpt[:limit]


def _execute_node(node: dict[str, Any], manifest: dict[str, Any] | None, *, root: Path, run_dir: Path, approve: bool, cache_dir: Path, summary_chars: int) -> NodeResult:
    started = time.monotonic()
    nid = str(node["id"])
    execution = _node_execution(node, manifest)
    kind = "plugin" if manifest is not None else "command"
    result = NodeResult(id=nid, kind=kind, status="pending", mode=_node_mode(node, manifest))
    tokens = [str(token) for token in (node.get("argv") or [])]
    if manifest is not None:
        cli = Path(manifest["_dir"]) / str(manifest.get("entry") or "cli.py")
        if not cli.is_file():
            result.status = "failed"; result.error = f"entry_missing:{cli}"; result.elapsed_ms = int((time.monotonic() - started) * 1000)
            return result
        command = [sys.executable, str(cli), *tokens]
        network_tokens = tokens
    else:
        command = [str(token) for token in (node.get("command") or [])]
        if command and command[0] in ("python", "python3", "py"):
            command[0] = sys.executable
        network_tokens = command
    requires_approval = bool(node.get("requires_approval") or execution.get("requires_approval") or node.get("mutates_workspace") or execution.get("mutates_workspace"))
    if requires_approval and not approve:
        result.status = "blocked"; result.error = "approval_required"; result.elapsed_ms = int((time.monotonic() - started) * 1000)
        return result
    timeout = int(node.get("timeout_seconds") or execution.get("timeout_seconds") or DEFAULT_TIMEOUT)
    allowed_exit = set(node.get("allowed_exit_codes") or [0])
    cacheable = bool(node.get("cache")) and bool(execution.get("cacheable")) and not (_has_network_arg(network_tokens) and not node.get("cache_network"))
    cache_key = _cache_key(node, manifest, root) if cacheable else None
    result.cache_key = cache_key
    if cache_key:
        cache_file = cache_dir / f"{cache_key}.json"
        if cache_file.is_file():
            cached = read_json(cache_file)
            outputs_ok = True
            for item in cached.get("artifacts", []):
                path = root / item["path"]
                if not path.is_file() or _sha(path) != item["sha256"]:
                    outputs_ok = False
                    break
            if outputs_ok:
                result.status = "cached"; result.cache_hit = True
                result.returncode = int(cached.get("returncode", 0)); result.summary = cached.get("summary") or {}
                result.stdout_excerpt = str(cached.get("stdout_excerpt") or ""); result.artifacts = cached.get("artifacts") or []
                result.elapsed_ms = int((time.monotonic() - started) * 1000)
                return result
    env = dict(os.environ); env.setdefault("PYTHONIOENCODING", "utf-8")
    try:
        completed = subprocess.run(command, cwd=str(root), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        result.status = "failed"; result.error = f"timeout_after_{timeout}s"; result.elapsed_ms = int((time.monotonic() - started) * 1000)
        return result
    except Exception as exc:  # noqa: BLE001
        result.status = "failed"; result.error = f"{type(exc).__name__}: {str(exc)[:300]}"; result.elapsed_ms = int((time.monotonic() - started) * 1000)
        return result
    logs = run_dir / "logs"; logs.mkdir(parents=True, exist_ok=True)
    stdout_path = logs / f"{nid}.stdout.txt"; stderr_path = logs / f"{nid}.stderr.txt"
    stdout_path.write_text(completed.stdout or "", encoding="utf-8"); stderr_path.write_text(completed.stderr or "", encoding="utf-8")
    result.returncode = completed.returncode
    result.stdout_ref = stdout_path.relative_to(root).as_posix() if stdout_path.is_relative_to(root) else str(stdout_path)
    result.stderr_ref = stderr_path.relative_to(root).as_posix() if stderr_path.is_relative_to(root) else str(stderr_path)
    parsed: Any = None
    try:
        parsed = json.loads((completed.stdout or "").strip()) if (completed.stdout or "").strip() else None
    except ValueError:
        parsed = None
    result.summary, result.stdout_excerpt = _compact_summary(parsed, completed.stdout or "", summary_chars)
    if completed.returncode not in allowed_exit:
        result.status = "failed"; result.error = f"exit_code:{completed.returncode}"
    else:
        result.status = "passed"
    for output in node.get("outputs") or []:
        path = (root / str(output)).resolve() if not Path(str(output)).is_absolute() else Path(str(output))
        if not path.is_file():
            result.status = "failed"; result.error = (result.error + "; " if result.error else "") + f"output_missing:{output}"
            continue
        rel = path.relative_to(root).as_posix() if path.is_relative_to(root) else str(path)
        result.artifacts.append({"path": rel, "bytes": path.stat().st_size, "sha256": _sha(path)})
    gate = node.get("gate") if isinstance(node.get("gate"), dict) else None
    if gate and isinstance(parsed, dict):
        block_status = set(str(x) for x in gate.get("block_on_status", []))
        status_value = str(parsed.get("status") or parsed.get("decision") or parsed.get("verdict") or "")
        findings = parsed.get("findings")
        severities = {str(f.get("severity")) for f in findings if isinstance(f, dict)} if isinstance(findings, list) else set()
        block_sev = set(str(x) for x in gate.get("block_on_severity", []))
        triggered = (status_value in block_status) or bool(severities & block_sev)
        result.gate = {"triggered": triggered, "status": status_value, "severities": sorted(severities), "block_on_status": sorted(block_status), "block_on_severity": sorted(block_sev)}
        if triggered and result.status == "passed":
            result.status = "blocked"; result.error = "gate_blocked"
    result.elapsed_ms = int((time.monotonic() - started) * 1000)
    if cacheable and result.status == "passed" and result.cache_key is not None:
        cache_dir.mkdir(parents=True, exist_ok=True)
        (cache_dir / f"{result.cache_key}.json").write_text(json.dumps({
            "schema_version": "vibe-delivery-pipeline-cache@1.0.0", "cache_key": result.cache_key,
            "plugin": manifest.get("id") if manifest else None, "argv": tokens, "returncode": result.returncode,
            "summary": result.summary, "stdout_excerpt": result.stdout_excerpt, "artifacts": result.artifacts,
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


def run_pipeline(pipeline_path: str | Path, *, root: str | Path | None = None, plugins_dir: str | Path | None = None, run_dir: str | Path | None = None, run_id: str | None = None, approve: bool = False, dry_run: bool = False, max_concurrency: int | None = None, summary_chars: int | None = None) -> dict[str, Any]:
    root_path = Path(root).expanduser().resolve() if root else Path(__file__).resolve().parents[2]
    pipeline = read_json(Path(pipeline_path).expanduser().resolve())
    plugins_path = Path(plugins_dir).expanduser().resolve() if plugins_dir else root_path / "plugins"
    errors = validate_pipeline(pipeline, root_path, plugins_path)
    if errors:
        raise PipelineError("invalid pipeline: " + ", ".join(errors))
    plugins = load_plugin_manifests(plugins_path)
    nodes = pipeline["nodes"]
    run_id = run_id or (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + hashlib.sha256(json.dumps(pipeline, sort_keys=True).encode()).hexdigest()[:6])
    run_path = Path(run_dir).expanduser().resolve() if run_dir else root_path / "reports" / "pipeline-runs" / run_id
    run_path.mkdir(parents=True, exist_ok=True)
    cache_dir = root_path / "reports" / "pipeline-cache"
    concurrency = int(max_concurrency or pipeline.get("max_concurrency") or 2)
    summary_chars = int(summary_chars or pipeline.get("summary_chars") or DEFAULT_SUMMARY_CHARS)
    started = time.monotonic()
    results: dict[str, NodeResult] = {}
    pending = {str(n["id"]): n for n in nodes}
    running: dict[Future[NodeResult], str] = {}
    if dry_run:
        for nid, node in pending.items():
            manifest = _node_manifest(node, plugins)
            results[nid] = NodeResult(id=nid, kind="plugin" if manifest else "command", status="planned", mode=_node_mode(node, manifest))
        pending.clear()
    else:
        with ThreadPoolExecutor(max_workers=max(1, concurrency)) as pool:
            while pending or running:
                progress = False
                for nid in list(pending):
                    node = pending[nid]
                    deps = list(node.get("depends_on") or [])
                    if not all(dep in results for dep in deps):
                        continue
                    if any(results[dep].status in ("failed", "blocked", "skipped") for dep in deps):
                        manifest = _node_manifest(node, plugins)
                        results[nid] = NodeResult(id=nid, kind="plugin" if manifest else "command", status="skipped", mode=_node_mode(node, manifest), error="dependency_not_passed")
                        pending.pop(nid); progress = True
                        continue
                    manifest = _node_manifest(node, plugins)
                    if _node_mode(node, manifest) == "async":
                        running[pool.submit(_execute_node, node, manifest, root=root_path, run_dir=run_path, approve=approve, cache_dir=cache_dir, summary_chars=summary_chars)] = nid
                        pending.pop(nid); progress = True
                    else:
                        results[nid] = _execute_node(node, manifest, root=root_path, run_dir=run_path, approve=approve, cache_dir=cache_dir, summary_chars=summary_chars)
                        pending.pop(nid); progress = True
                if not progress and running:
                    done, _ = wait(list(running), return_when=FIRST_COMPLETED)
                    for fut in done:
                        nid = running.pop(fut)
                        try:
                            results[nid] = fut.result()
                        except Exception as exc:  # noqa: BLE001
                            results[nid] = NodeResult(id=nid, kind="unknown", status="failed", mode="async", error=f"{type(exc).__name__}: {str(exc)[:300]}")
                elif not progress and pending:
                    for nid in list(pending):
                        results[nid] = NodeResult(id=nid, kind="unknown", status="failed", mode="sync", error="unresolved_dependency_cycle")
                    pending.clear()
    finished = time.monotonic()
    failed = [r.id for r in results.values() if r.status in ("failed", "blocked")]
    mutating = any(bool(n.get("mutates_workspace") or _node_execution(n, _node_manifest(n, plugins)).get("mutates_workspace") or _node_execution(n, _node_manifest(n, plugins)).get("mutates_site")) for n in nodes)
    manifest_out = {
        "schema_version": SCHEMA, "run_id": run_id, "pipeline_id": pipeline.get("id"), "stage": pipeline.get("stage"),
        "workspace": pipeline.get("workspace"), "started_at": _now(), "finished_at": _now(),
        "elapsed_ms": int((finished - started) * 1000), "status": "blocked" if failed else "passed",
        "errors": [f"{r.id}:{r.error or r.status}" for r in results.values() if r.id in failed],
        "context": {"summary_chars": summary_chars, "mode": "artifact-refs-and-summaries", "full_logs": str(run_path / "logs")},
        "nodes": [results[str(n["id"])].as_dict() for n in nodes],
        "artifacts": [dict(item, node=r.id) for r in results.values() for item in r.artifacts],
        "policy": {"read_only": not mutating, "approval_used": approve},
    }
    (run_path / "run.json").write_text(json.dumps(manifest_out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest_out
