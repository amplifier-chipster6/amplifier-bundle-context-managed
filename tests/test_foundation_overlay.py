"""Tests for the reusable Foundation + context-managed app overlay."""

from pathlib import Path

import yaml

OVERLAY = Path(__file__).parent.parent / "bundles" / "foundation-context-managed.yaml"


def read_overlay() -> dict:
    return yaml.safe_load(OVERLAY.read_text())


def test_overlay_exists_and_is_valid_yaml():
    assert OVERLAY.exists()
    assert isinstance(read_overlay(), dict)


def test_overlay_includes_foundation():
    assert read_overlay()["includes"] == [{"bundle": "foundation"}]


def test_overlay_replaces_context_provider_with_remote_context_managed():
    context = read_overlay()["session"]["context"]
    assert context["module"] == "context-managed"
    assert context["source"].endswith(
        "amplifier-bundle-context-managed@main#subdirectory=modules/context-managed"
    )


def test_overlay_adds_transcript_tool_from_same_repository():
    tool = read_overlay()["tools"][0]
    assert tool["module"] == "tool-transcript"
    assert tool["source"].endswith(
        "amplifier-bundle-context-managed@main#subdirectory=modules/tool-transcript"
    )
    assert tool["config"]["rate_limit_per_turn"] == 3


def test_overlay_includes_managed_context_guidance():
    includes = read_overlay()["context"]["include"]
    assert includes == [
        "context-managed-foundation:context/summary-instructions.md"
    ]
