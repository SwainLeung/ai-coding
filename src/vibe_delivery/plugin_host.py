# -*- coding: utf-8 -*-
"""轻量插件宿主（Everything is a plugin 的工程化最小实现）。

设计对照 DSH：插件清单声明能力；apply(ctx) 进入运行时，dispose(ctx) 退出；
服务按名字注入；工具是模型可见的 JSON Schema 表面；enable/disable/reload 由宿主管理。
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import time
import types
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from .plugin_signing import public_from_hex, verify

API_VERSION = 1


class PluginError(RuntimeError):
    pass


class ServiceError(PluginError):
    pass


class ToolError(PluginError):
    pass


class ApprovalRequired(PluginError):
    pass


@dataclass
class Tool:
    name: str
    description: str
    parameters: dict
    handler: Callable[[dict], Any]
    plugin: str
    danger: str = "read"  # read | write

    def schema(self) -> dict:
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters,
            "danger": self.danger,
            "plugin": self.plugin,
        }


@dataclass
class Service:
    name: str
    version: str
    obj: Any
    provider: str


@dataclass
class PluginRecord:
    plugin_id: str
    manifest: dict
    directory: Path
    module: Any
    ctx: "PluginContext"
    services: list[str] = field(default_factory=list)
    tools: list[str] = field(default_factory=list)


class PluginContext:
    def __init__(self, host: "PluginHost", plugin_id: str, directory: Path) -> None:
        self.host = host
        self.plugin_id = plugin_id
        self.directory = directory
        self.root = host.root

    def register_service(self, name: str, version: str, obj: Any) -> None:
        self.host._register_service(self.plugin_id, name, version, obj)

    def get_service(self, name: str, version: str | None = None) -> Any:
        service = self.host.services.get(name)
        if service is None:
            raise ServiceError(f"service not available: {name}")
        if version is not None and service.version != version:
            raise ServiceError(f"service {name} version mismatch: need {version}, got {service.version}")
        return service.obj

    def register_tool(self, spec: dict) -> None:
        self.host._register_tool(self.plugin_id, spec)

    def log(self, message: str) -> None:
        self.host.events.append({"plugin": self.plugin_id, "message": message})


class PluginHost:
    def __init__(
        self,
        root: Path,
        *,
        plugins_dir: Path | None = None,
        state_path: Path | None = None,
        trust: dict | None = None,
        approvals_path: Path | None = None,
    ) -> None:
        self.root = root.resolve()
        self.plugins_dir = (plugins_dir or self.root / "plugins").resolve()
        self.state_path = (state_path or self.root / "config" / "plugins.json").resolve()
        self.trust = trust
        self.approvals_path = (approvals_path or self.root / "reports" / "plugin-approvals.jsonl").resolve()
        self._fingerprint = ""
        self.manifests: dict[str, dict] = {}
        self.records: dict[str, PluginRecord] = {}
        self.services: dict[str, Service] = {}
        self.tools: dict[str, Tool] = {}
        self.events: list[dict] = []

    # ---------- discovery / state ----------
    def discover(self) -> dict[str, dict]:
        self.manifests = {}
        if not self.plugins_dir.is_dir():
            return self.manifests
        for directory in sorted(self.plugins_dir.iterdir()):
            manifest_path = directory / "plugin.json"
            if not directory.is_dir() or not manifest_path.is_file():
                continue
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            for key in ("id", "version", "api_version", "entry"):
                if key not in manifest:
                    raise PluginError(f"{manifest_path}: missing {key}")
            if int(manifest["api_version"]) != API_VERSION:
                raise PluginError(f"{manifest['id']}: unsupported api_version {manifest['api_version']}")
            kind = str(manifest.get("kind") or "runtime")
            if kind == "local-cli":
                # Local CLI plugins are Agent-invoked tools with their own quality gates;
                # they do not participate in the runtime host lifecycle.
                continue
            if kind != "runtime":
                raise PluginError(f"{manifest['id']}: unsupported plugin kind {kind}")
            if manifest["id"] in self.manifests:
                raise PluginError(f"duplicate plugin id: {manifest['id']}")
            entry = directory / manifest["entry"]
            if not entry.is_file():
                raise PluginError(f"{manifest['id']}: entry not found: {entry}")
            self.manifests[manifest["id"]] = manifest
        return self.manifests

    def _read_state(self) -> list[str]:
        if self.state_path.is_file():
            data = json.loads(self.state_path.read_text(encoding="utf-8"))
            return list(data.get("enabled", []))
        return sorted(self.manifests)

    def _write_state(self, enabled: list[str]) -> None:
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        self.state_path.write_text(
            json.dumps({"schema_version": "vibe-delivery-plugins@1.0.0", "enabled": enabled}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    # ---------- trust / watch ----------
    def _trust_config(self) -> dict:
        if self.trust is not None:
            return self.trust
        path = self.root / "config" / "plugin-trust.json"
        if path.is_file():
            return json.loads(path.read_text(encoding="utf-8-sig"))
        return {}

    def _check_trust(self, directory: Path, manifest: dict) -> None:
        plugins_root = self.plugins_dir.resolve()
        try:
            directory.resolve().relative_to(plugins_root)
        except ValueError as exc:
            raise PluginError(f"{manifest['id']}: plugin source escapes plugins dir") from exc
        trust = self._trust_config()
        source = manifest.get("source")
        if source and source not in trust.get("allowed_sources", ["plugins"]):
            raise PluginError(f"{manifest['id']}: source not allowed: {source}")
        sig = directory / "plugin.sig"
        key_hex = (trust.get("public_keys") or {}).get(manifest["id"]) or trust.get("public_key")
        if sig.is_file():
            if not key_hex:
                if trust.get("verify_if_signed", True):
                    raise PluginError(f"{manifest['id']}: signature present but no public key configured")
                return
            ok, message = verify(directory, manifest, public_from_hex(key_hex))
            if not ok:
                raise PluginError(f"{manifest['id']}: {message}")
        elif trust.get("require_signature"):
            raise PluginError(f"{manifest['id']}: unsigned plugin rejected")

    def fingerprint(self) -> str:
        digest = hashlib.sha256()
        if self.plugins_dir.is_dir():
            for path in sorted(self.plugins_dir.rglob("*")):
                if not path.is_file() or "__pycache__" in path.parts or path.suffix == ".pyc":
                    continue
                digest.update(path.relative_to(self.plugins_dir).as_posix().encode("utf-8"))
                digest.update(path.read_bytes())
        for extra in (self.state_path, self.root / "config" / "plugin-trust.json"):
            if extra.is_file():
                digest.update(extra.read_bytes())
        return digest.hexdigest()

    def reload_if_changed(self) -> bool:
        current = self.fingerprint()
        if current != self._fingerprint:
            self.reload()
            return True
        return False

    def watch(self, interval: float = 1.0, duration: float | None = None, max_reloads: int | None = None) -> list[str]:
        started = time.monotonic()
        reloads: list[str] = []
        while True:
            time.sleep(max(0.01, interval))
            if self.reload_if_changed():
                stamp = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
                reloads.append(stamp)
                self.events.append({"plugin": "host", "message": f"reloaded at {stamp}"})
            if max_reloads is not None and len(reloads) >= max_reloads:
                break
            if duration is not None and time.monotonic() - started >= duration:
                break
        return reloads

    # ---------- lifecycle ----------
    def load(self) -> "PluginHost":
        self.discover()
        enabled = self._read_state()
        for plugin_id in enabled:
            if plugin_id not in self.manifests:
                raise PluginError(f"enabled plugin not found: {plugin_id}")
        order = self._resolve_order(enabled)
        for plugin_id in order:
            self._apply(self.manifests[plugin_id])
        self._fingerprint = self.fingerprint()
        return self

    def _resolve_order(self, enabled: list[str]) -> list[str]:
        ordered: list[str] = []
        visiting: set[str] = set()

        def visit(plugin_id: str) -> None:
            if plugin_id in ordered:
                return
            if plugin_id in visiting:
                raise PluginError(f"cyclic plugin dependency: {plugin_id}")
            visiting.add(plugin_id)
            for dep in self.manifests[plugin_id].get("requires", []):
                if dep not in enabled:
                    raise PluginError(f"{plugin_id} requires {dep}, which is not enabled")
                visit(dep)
            visiting.discard(plugin_id)
            ordered.append(plugin_id)

        for plugin_id in enabled:
            visit(plugin_id)
        return ordered

    def _apply(self, manifest: dict) -> None:
        plugin_id = manifest["id"]
        directory = self.plugins_dir / plugin_id
        self._check_trust(directory, manifest)
        entry = directory / manifest["entry"]
        module_name = f"_vibe_plugin_{plugin_id.replace('-', '_')}_{hashlib.sha1(str(entry).encode()).hexdigest()[:8]}"
        module = types.ModuleType(module_name)
        module.__file__ = str(entry)
        try:
            code = compile(entry.read_text(encoding="utf-8"), str(entry), "exec")
            exec(code, module.__dict__)
        except Exception as exc:
            raise PluginError(f"{plugin_id}: cannot load {entry}: {exc}") from exc
        ctx = PluginContext(self, plugin_id, directory)
        record = PluginRecord(plugin_id, manifest, directory, module, ctx)
        self.records[plugin_id] = record
        try:
            apply_fn = getattr(module, "apply", None)
            if apply_fn is None:
                raise PluginError(f"{plugin_id}: plugin.py has no apply(ctx)")
            apply_fn(ctx)
        except Exception as exc:
            self._dispose_record(record, call_dispose=False)
            raise PluginError(f"{plugin_id}: apply failed: {exc}") from exc

    def _dispose_record(self, record: PluginRecord, *, call_dispose: bool = True) -> None:
        if call_dispose and hasattr(record.module, "dispose"):
            try:
                record.module.dispose(record.ctx)
            except Exception:
                pass
        for name in record.tools:
            self.tools.pop(name, None)
        for name in record.services:
            service = self.services.get(name)
            if service is not None and service.provider == record.plugin_id:
                self.services.pop(name, None)
        self.records.pop(record.plugin_id, None)

    def reload(self) -> "PluginHost":
        for record in list(self.records.values()):
            self._dispose_record(record)
        self.services.clear()
        self.tools.clear()
        return self.load()

    def enable(self, plugin_id: str) -> None:
        self.discover()
        if plugin_id not in self.manifests:
            raise PluginError(f"unknown plugin: {plugin_id}")
        enabled = self._read_state()
        if plugin_id in enabled:
            return
        missing = [dep for dep in self.manifests[plugin_id].get("requires", []) if dep not in enabled]
        if missing:
            raise PluginError(f"{plugin_id} requires: {', '.join(missing)}")
        previous = list(enabled)
        self._write_state(enabled + [plugin_id])
        try:
            self.reload()
        except Exception:
            self._write_state(previous)
            self.reload()
            raise

    def disable(self, plugin_id: str) -> None:
        self.discover()
        enabled = self._read_state()
        if plugin_id not in enabled:
            return
        dependents = [pid for pid in enabled if pid != plugin_id and plugin_id in self.manifests.get(pid, {}).get("requires", [])]
        if dependents:
            raise PluginError(f"{plugin_id} is required by: {', '.join(dependents)}")
        self._write_state([pid for pid in enabled if pid != plugin_id])
        self.reload()

    # ---------- service / tool registration ----------
    def _register_service(self, plugin_id: str, name: str, version: str, obj: Any) -> None:
        if name in self.services:
            raise ServiceError(f"service already registered: {name} (by {self.services[name].provider})")
        self.services[name] = Service(name, version, obj, plugin_id)
        self.records[plugin_id].services.append(name)

    def _register_tool(self, plugin_id: str, spec: dict) -> None:
        for key in ("name", "description", "parameters", "handler"):
            if key not in spec:
                raise ToolError(f"{plugin_id}: tool missing {key}")
        if spec["name"] in self.tools:
            raise ToolError(f"tool already registered: {spec['name']}")
        tool = Tool(
            name=spec["name"],
            description=spec["description"],
            parameters=spec["parameters"],
            handler=spec["handler"],
            plugin=plugin_id,
            danger=spec.get("danger", "read"),
        )
        self.tools[tool.name] = tool
        self.records[plugin_id].tools.append(tool.name)

    # ---------- model surface ----------
    def list_plugins(self) -> list[dict]:
        enabled = set(self.records)
        return [
            {
                "id": manifest["id"],
                "version": manifest["version"],
                "description": manifest.get("description", ""),
                "enabled": manifest["id"] in enabled,
                "provides": manifest.get("provides", []),
                "requires": manifest.get("requires", []),
                "tools": manifest.get("tools", []),
            }
            for manifest in self.manifests.values()
        ]

    def list_tools(self) -> list[dict]:
        return [tool.schema() for tool in self.tools.values()]

    def _record_approval(self, record: dict) -> None:
        self.approvals_path.parent.mkdir(parents=True, exist_ok=True)
        with self.approvals_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")

    def call_tool(self, name: str, args: dict | None = None, approval: dict | None = None) -> Any:
        tool = self.tools.get(name)
        if tool is None:
            raise ToolError(f"unknown or disabled tool: {name}")
        args = args or {}
        _validate_args(tool.parameters, args)
        is_write = tool.danger == "write"
        base_record = {
            "at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
            "tool": name,
            "plugin": tool.plugin,
            "args_sha256": hashlib.sha256(json.dumps(args, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest(),
        }
        if is_write:
            approved = isinstance(approval, dict) and approval.get("approved") is True
            approver = str((approval or {}).get("approver", "")).strip()
            reason = str((approval or {}).get("reason", "")).strip()
            approval_id = str((approval or {}).get("approval_id", "")).strip()
            approved_args_hash = str((approval or {}).get("args_sha256") or (approval or {}).get("approved_args_sha256") or "").strip()
            expires_at = (approval or {}).get("expires_at")
            if not approved or not approver or not reason:
                self._record_approval({**base_record, "decision": "denied", "approver": approver, "reason": reason, "approval_id": approval_id})
                raise ApprovalRequired(f"{name} is a write tool; approval with approver and reason is required")
            if approved_args_hash and approved_args_hash != base_record["args_sha256"]:
                self._record_approval({**base_record, "decision": "denied", "approver": approver, "reason": "approval_args_hash_mismatch", "approval_id": approval_id, "approved_args_sha256": approved_args_hash})
                raise ApprovalRequired(f"{name} approval args hash does not match the current arguments")
            if expires_at:
                try:
                    expiry = datetime.fromisoformat(str(expires_at).replace("Z", "+00:00"))
                    if expiry < datetime.now(timezone.utc):
                        self._record_approval({**base_record, "decision": "denied", "approver": approver, "reason": "approval_expired", "approval_id": approval_id})
                        raise ApprovalRequired(f"{name} approval has expired")
                except ValueError:
                    self._record_approval({**base_record, "decision": "denied", "approver": approver, "reason": "approval_expiry_invalid", "approval_id": approval_id})
                    raise ApprovalRequired(f"{name} approval expires_at is invalid")
            self._record_approval({**base_record, "decision": "approved", "approver": approver, "reason": reason, "approval_id": approval_id, "approved_args_sha256": approved_args_hash or None, "review_bundle_hash": (approval or {}).get("review_bundle_hash")})
        try:
            result = tool.handler(args)
        except ToolError:
            raise
        except Exception as exc:
            if is_write:
                self._record_approval({**base_record, "decision": "error", "approver": approver, "reason": reason, "error": str(exc)})
            raise ToolError(f"{name} failed: {exc}") from exc
        try:
            json.dumps(result, ensure_ascii=False)
        except TypeError as exc:
            raise ToolError(f"{name} returned non-JSON result") from exc
        return result


def _validate_args(schema: dict, args: dict) -> None:
    if not isinstance(args, dict):
        raise ToolError("arguments must be an object")
    props = schema.get("properties", {})
    for key in schema.get("required", []):
        if key not in args:
            raise ToolError(f"missing required argument: {key}")
    if schema.get("additionalProperties") is False:
        for key in args:
            if key not in props:
                raise ToolError(f"unknown argument: {key}")
    for key, value in args.items():
        rule = props.get(key)
        if not rule:
            continue
        expected = rule.get("type")
        checks = {
            "string": isinstance(value, str),
            "integer": isinstance(value, int) and not isinstance(value, bool),
            "number": isinstance(value, (int, float)) and not isinstance(value, bool),
            "boolean": isinstance(value, bool),
            "array": isinstance(value, list),
            "object": isinstance(value, dict),
        }
        if expected in checks and not checks[expected]:
            raise ToolError(f"argument {key} must be {expected}")
        if "enum" in rule and value not in rule["enum"]:
            raise ToolError(f"argument {key} must be one of {rule['enum']}")
