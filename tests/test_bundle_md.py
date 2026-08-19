"""Tests for bundle.md frontmatter and content requirements.

Acceptance criteria:
1. bundle.md contains valid YAML frontmatter for the standalone bundle
2. The standalone bundle configures context-managed before tool-transcript
3. The managed-context guidance is referenced
"""

from pathlib import Path

import yaml

BUNDLE_MD = Path(__file__).parent.parent / "bundle.md"


def parse_bundle_md():
    """Parse bundle.md into frontmatter dict and body string."""
    content = BUNDLE_MD.read_text()
    assert content.startswith("---"), "bundle.md must start with YAML frontmatter"
    # Split out frontmatter
    parts = content.split("---", 2)
    # parts[0] is empty, parts[1] is YAML, parts[2] is body
    assert len(parts) == 3, "bundle.md must have opening and closing --- for frontmatter"
    frontmatter = yaml.safe_load(parts[1])
    body = parts[2]
    return frontmatter, body


class TestFrontmatter:
    def test_bundle_name(self):
        fm, _ = parse_bundle_md()
        assert fm["bundle"]["name"] == "context-managed"

    def test_bundle_version(self):
        fm, _ = parse_bundle_md()
        assert fm["bundle"]["version"] == "0.1.0"

    def test_session_uses_context_managed(self):
        fm, _ = parse_bundle_md()
        assert fm["session"]["context"]["module"] == "context-managed"

    def test_tools_include_transcript(self):
        fm, _ = parse_bundle_md()
        assert any(tool["module"] == "tool-transcript" for tool in fm["tools"])


class TestBodyContent:
    def test_heading_present(self):
        _, body = parse_bundle_md()
        assert "# Context Managed Bundle" in body

    def test_context_manager_and_transcript_are_documented(self):
        _, body = parse_bundle_md()
        body_lower = body.lower()
        assert "context-managed" in body_lower
        assert "persistent transcript" in body_lower
        assert "transcript" in body_lower

    def test_transcript_is_persistent(self):
        _, body = parse_bundle_md()
        assert "persistent transcript" in body.lower()

    def test_context_instructions_reference(self):
        _, body = parse_bundle_md()
        assert "@context-managed:context/summary-instructions.md" in body
