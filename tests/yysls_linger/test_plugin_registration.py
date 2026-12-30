"""yysls_linger 作为外置公开插件的注册声明：清单发现、依赖顺序与数据契约。"""

from __future__ import annotations

from pathlib import Path

import pytest

from lvjiang.runtime.plugins import (
    PluginHost,
    discover_manifest,
    load_core_plugins,
    load_ui_plugins,
    plan_plugins,
)

_REPO_ROOT = Path(__file__).resolve().parents[2]
_YYSLS_SPEC = f"yysls@{_REPO_ROOT / 'yysls'}"
_LINGER_SPEC = f"yysls_linger@{_REPO_ROOT / 'yysls_linger'}"


def test_yysls_linger_is_discoverable_plugin():
    manifest = discover_manifest(_LINGER_SPEC)
    assert manifest is not None
    assert manifest.id == "yysls_linger"


def test_linger_requires_yysls_and_rejects_standalone_registration():
    """单独加载 yysls_linger 必须在规划期报错，确保菜单宿主燕云已就位。"""
    manifest = discover_manifest(_LINGER_SPEC)
    assert manifest is not None
    assert manifest.requires == ("yysls",)
    with pytest.raises(RuntimeError, match="yysls"):
        plan_plugins([_LINGER_SPEC], explicit_specs=[_LINGER_SPEC], host=PluginHost())


def test_linger_registers_config_policy_sync_and_menu():
    """配置策略、文档同步与菜单构建声明齐备。"""
    manifest = discover_manifest(_LINGER_SPEC)
    assert manifest is not None
    assert manifest.entrypoints.config_policy == "lvjiang.apps.yysls_linger.runtime.assembly.config_policy:register"
    assert "lvjiang.apps.yysls_linger.runtime.assembly.sync_documents" in manifest.core.sync_document_modules
    assert "lvjiang.apps.yysls_linger.ui.menu:build_menu" in manifest.ui.menu_builders


def test_yysls_and_linger_declarative_assembly_in_isolated_host():
    host = PluginHost()
    plan = plan_plugins(
        [_LINGER_SPEC, _YYSLS_SPEC],
        explicit_specs=[_LINGER_SPEC, _YYSLS_SPEC],
        host=host,
    )
    assert [item.id for item in plan.items] == ["yysls", "yysls_linger"]
    load_core_plugins(plan, host=host)
    load_ui_plugins(plan, host=host)

    assert host.app_ids() == ("yysls", "yysls_linger")
    assert len(host.menu_builders()) == 2
