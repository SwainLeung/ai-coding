# -*- coding: utf-8 -*-
"""轻量插件宿主（Everything is a plugin 的工程化最小实现）。

设计对照 DSH：插件清单声明能力；apply(ctx) 进入运行时，dispose(ctx) 退出；
服务按名字注入；工具是模型可见的 JSON Schema 表面；enable/disable/reload 由宿主管理。
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

API_VERSION = 1


class PluginError(RuntimeError):
    pass


class ServiceError(PluginError):
    pass


class ToolError(PluginError):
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
    def __init__(self, root: Path, *, plugins_dir: Path | None = None, state_path: Path | None = None) -> None:
        self.root = root.resolve()
        self.plugins_dir = (plugins_dir or self.root / "plugins").resolve()
        self.state_path = (state_path or self.root / "config" / "plugins.json").resolve()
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
        entry = directory / manifest["entry"]
        module_name = f"_vibe_plugin_{plugin_id.replace('-', '_')}_{hashlib.sha1(str(entry).encode()).hexdigest()[:8]}"
        spec = importlib.util.spec_from_file_location(module_name, entry)
        if spec is None or spec.loader is None:
            raise PluginError(f"{plugin_id}: cannot load {entry}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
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

    def call_tool(self, name: str, args: dict | None = None) -> Any:
        tool = self.tools.get(name)
        if tool is None:
            raise ToolError(f"unknown or disabled tool: {name}")
        args = args or {}
        _validate_args(tool.parameters, args)
        try:
            result = tool.handler(args)
        except ToolError:
            raise
        except Exception as exc:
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
