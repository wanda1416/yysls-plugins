"""yysls_story 作为外置公开插件的注册声明：清单发现、依赖顺序与失败边界。"""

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
_STORY_SPEC = f"yysls_story@{_REPO_ROOT / 'yysls_story'}"


def test_yysls_story_is_discoverable_plugin():
    manifest = discover_manifest(_STORY_SPEC)
    assert manifest is not None
    assert manifest.id == "yysls_story"


def test_story_requires_yysls_and_rejects_standalone_registration():
    """单独加载 yysls_story 必须在规划期报错，而不是进入半工作状态。"""
    manifest = discover_manifest(_STORY_SPEC)
    assert manifest is not None
    assert manifest.requires == ("yysls",)
    with pytest.raises(RuntimeError, match="yysls"):
        plan_plugins([_STORY_SPEC], explicit_specs=[_STORY_SPEC], host=PluginHost())


def test_story_registers_after_yysls():
    """依赖满足时正常注册；菜单/builtin/config_policy/startup 声明齐备。"""
    manifest = discover_manifest(_STORY_SPEC)
    assert manifest is not None
    assert "lvjiang.apps.yysls_story.workflows.builtins" in manifest.core.builtin_modules
    assert any(d.path == "yysls_story/auto_plot" for d in manifest.config_policy.versioned_dirs)
    assert manifest.core.on_startup
    assert manifest.ui.menu_builders


def test_yysls_and_story_declarative_assembly_in_isolated_host():
    host = PluginHost()
    plan = plan_plugins(
        [_STORY_SPEC, _YYSLS_SPEC],
        explicit_specs=[_STORY_SPEC, _YYSLS_SPEC],
        host=host,
    )
    assert [item.id for item in plan.items] == ["yysls", "yysls_story"]
    load_core_plugins(plan, host=host)
    load_ui_plugins(plan, host=host)

    assert host.app_ids() == ("yysls", "yysls_story")
    assert host.brandings() == ()
    assert [t.id for t in host.left_tabs()] == []
    assert [t.id for t in host.right_tabs()] == ["yysls.loadout"]
