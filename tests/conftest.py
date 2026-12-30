"""测试装配：定位 lvjiang 宿主源码，并把本仓库下全部公开插件挂成 lvjiang.apps.<插件 id>。"""
from __future__ import annotations

import os
import sys
from pathlib import Path

# 页签是 PyQt6 控件，测试进程必须离屏跑，否则无桌面的环境会直接崩。
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

REPO_ROOT = Path(__file__).resolve().parents[1]
PLUGIN_ROOT = REPO_ROOT / "yysls_chess"


def _resolve_host_root() -> Path:
    env_home = os.environ.get("LVJIANG_HOME")
    if env_home:
        return Path(env_home)
    # 1. 作为 submodule 挂在 <lvjiang>/plugins/yysls-plugins
    if len(REPO_ROOT.parents) >= 2 and (REPO_ROOT.parents[1] / "src" / "lvjiang").is_dir():
        return REPO_ROOT.parents[1]
    # 2. 独立检出在与 lvjiang 同级的目录
    return REPO_ROOT.parent / "lvjiang"


HOST_ROOT = _resolve_host_root()
HOST_SRC = HOST_ROOT / "src"

if not HOST_SRC.is_dir():
    raise RuntimeError(
        f"找不到 lvjiang 宿主源码：{HOST_SRC}。请用 LVJIANG_HOME 指定 lvjiang 仓库根目录。"
    )

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
if str(HOST_ROOT) not in sys.path:
    sys.path.insert(0, str(HOST_ROOT))
if str(HOST_SRC) not in sys.path:
    sys.path.insert(0, str(HOST_SRC))
os.environ.setdefault("LVJIANG_HOME", str(HOST_ROOT))

import pytest  # noqa: E402

from lvjiang.runtime.plugins import (  # noqa: E402
    _mount_app,
    load_config_policies,
    order_plugins_by_dependencies,
)
from lvjiang.runtime.plugins.loader import _resolve_symbol  # noqa: E402
from lvjiang.runtime.plugins.manifest import parse_manifest_toml  # noqa: E402

# 复用宿主测试防线与状态隔离夹具（当 pytest 直接以插件目录或从宿主根目录跑本目录时，
# tests/conftest.py 不在父级目录链里，必须显式引入）。
from tests.conftest import (  # noqa: E402,F401
    _initialize_scene_registry_from_real_config,
    _isolate_clipboard,
    _isolate_node_role,
    _isolate_profile_store,
    _isolate_session_store,
    _isolate_workflow_diagnostic_images,
    _isolated_instance_id,
    _isolated_target_locks,
    _no_native_dialogs,
    _no_qt_modal_dialogs,
    _no_stuck_keyboard_modifiers,
    _qt_runs_offscreen,
    _reset_task_executors,
    distributed_plans_store,
)

_discovered_manifests = []
for _candidate in sorted(REPO_ROOT.iterdir(), key=lambda p: p.name.lower()):
    if not _candidate.is_dir() or _candidate.name.startswith("."):
        continue
    _toml = _candidate / "plugin.toml"
    if not _toml.is_file():
        continue
    _manifest = parse_manifest_toml(_toml.read_text(encoding="utf-8"), root_path=_candidate)
    _mount_app(_manifest.id, _candidate)
    _discovered_manifests.append((_manifest, _candidate))

_ordered_pairs = order_plugins_by_dependencies(
    _discovered_manifests,
    get_id=lambda pair: pair[0].id,
    get_requires=lambda pair: pair[0].requires,
    get_after=lambda pair: pair[0].after,
)
_ordered_specs = [f"{m.id}@{path}" for m, path in _ordered_pairs]
load_config_policies(_ordered_specs)

_SUBMODULE_RELOAD_CALLBACKS: list | None = None


def _reload_submodule_plugins() -> None:
    """按本仓库插件在 plugin.toml 声明的 on_config_reload 回调清理插件单例缓存。"""
    global _SUBMODULE_RELOAD_CALLBACKS
    if _SUBMODULE_RELOAD_CALLBACKS is None:
        callbacks = []
        for manifest, _path in _ordered_pairs:
            for ref in manifest.core.on_config_reload:
                try:
                    callbacks.append(_resolve_symbol(ref))
                except Exception:  # noqa: BLE001
                    continue
        _SUBMODULE_RELOAD_CALLBACKS = callbacks
    for callback in _SUBMODULE_RELOAD_CALLBACKS:
        callback()


@pytest.fixture(autouse=True)
def _reset_submodule_plugin_configuration(_isolate_session_store):  # noqa: F811
    """每个用例前后复位本仓库外置插件的配置/会话单例缓存。"""
    _reload_submodule_plugins()
    yield
    _reload_submodule_plugins()
