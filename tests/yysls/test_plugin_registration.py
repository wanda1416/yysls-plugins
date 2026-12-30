"""yysls 作为外置公开插件的注册声明：清单发现、Tab 与工作流范围。"""
from pathlib import Path

from lvjiang.runtime.plugins import discover_manifest

_REPO_ROOT = Path(__file__).resolve().parents[2]
_YYSLS_SPEC = f"yysls@{_REPO_ROOT / 'yysls'}"


def test_yysls_is_a_discoverable_plugin():
    manifest = discover_manifest(_YYSLS_SPEC)
    assert manifest is not None
    assert manifest.id == "yysls"


def test_yysls_plugin_does_not_include_optional_gather():
    manifest = discover_manifest(_YYSLS_SPEC)
    assert manifest is not None
    workflow_ids = {wf_id for wf_id, _ in manifest.core.workflows}
    assert "auto_gather" not in workflow_ids
    assert manifest.ui.left_tabs == ()
