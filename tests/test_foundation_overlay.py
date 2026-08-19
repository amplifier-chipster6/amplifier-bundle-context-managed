"""Behavioral composition tests for the Foundation + managed-context overlay."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

OVERLAY = Path(__file__).parent.parent / "bundles" / "foundation-context-managed.yaml"
REPO_ROOT = OVERLAY.parent.parent
SUMMARY_INSTRUCTIONS = REPO_ROOT / "context" / "summary-instructions.md"


def read_overlay() -> dict:
    return yaml.safe_load(OVERLAY.read_text())


def test_overlay_declares_repository_namespace_root():
    """Nested bundle resources resolve from the repository root, not bundles/."""
    assert read_overlay()["bundle"]["namespace_root"] == ".."


@pytest.mark.asyncio
async def test_foundation_overlay_composes_and_resolves_root_context(tmp_path: Path):
    """Load a Foundation base plus the nested overlay through BundleRegistry."""
    foundation_dir = tmp_path / "foundation"
    foundation_dir.mkdir()
    (foundation_dir / "bundle.md").write_text(
        "---\n"
        "bundle:\n"
        "  name: foundation\n"
        "  version: 1.0.0\n"
        "session:\n"
        "  orchestrator:\n"
        "    module: loop-streaming\n"
        "---\n"
    )

    from amplifier_foundation.registry import BundleRegistry

    registry = BundleRegistry(home=tmp_path / "amplifier-home")
    registry.register({"foundation": f"file://{foundation_dir}"})
    bundle = await registry._load_single(
        f"file://{REPO_ROOT}#subdirectory=bundles/{OVERLAY.name}"
    )
    bundle.resolve_pending_context()

    assert bundle.session["orchestrator"]["module"] == "loop-streaming"
    assert bundle.session["context"]["module"] == "context-managed"
    assert any(tool["module"] == "tool-transcript" for tool in bundle.tools)

    context_key = "context-managed-foundation:context/summary-instructions.md"
    assert bundle.context[context_key].resolve() == SUMMARY_INSTRUCTIONS.resolve()
