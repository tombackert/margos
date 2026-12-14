"""Tests for tools/release.py: version bumping and release-readiness checks."""

from __future__ import annotations

from pathlib import Path

import pytest

from tools.release import (
    ROOT,
    VERSION_PATTERNS,
    bump_version,
    check_release,
    normalize_version,
)


def _seed_repo(tmp_path: Path, version: str = "0.1.0") -> Path:
    (tmp_path / "margos").mkdir()
    (tmp_path / "docs" / "release-notes").mkdir(parents=True)
    (tmp_path / "pyproject.toml").write_text(
        f'[project]\nname = "margos"\nversion = "{version}"\n', encoding="utf-8"
    )
    (tmp_path / "margos" / "__init__.py").write_text(
        f'"""Margos."""\n\n__version__ = "{version}"\n', encoding="utf-8"
    )
    (tmp_path / "docs" / "index.html").write_text(
        f'<span class="ver">v{version}</span>\n<p>MARGoS v{version} · Research</p>\n',
        encoding="utf-8",
    )
    (tmp_path / "CHANGELOG.md").write_text(
        "# Changelog\n\n## [Unreleased]\n", encoding="utf-8"
    )
    return tmp_path


def test_normalize_version() -> None:
    assert normalize_version("0.2.0") == "0.2.0"
    assert normalize_version("v0.2.0") == "0.2.0"
    with pytest.raises(ValueError):
        normalize_version("0.2")


def test_bump_and_check_release(tmp_path: Path) -> None:
    root = _seed_repo(tmp_path)

    changed = bump_version(root, "0.2.0")
    assert changed == ["pyproject.toml", "margos/__init__.py", "docs/index.html"]
    assert bump_version(root, "0.2.0") == []
    html = (root / "docs" / "index.html").read_text(encoding="utf-8")
    assert "v0.1.0" not in html and html.count("v0.2.0") == 2

    # Missing release notes and changelog entry are flagged
    errors = check_release(root, "0.2.0", allow_dirty=True)
    assert any("docs/release-notes/v0.2.0.md" in e for e in errors)
    assert any("CHANGELOG.md" in e for e in errors)

    # Notes without any section are flagged
    notes = root / "docs" / "release-notes" / "v0.2.0.md"
    notes.write_text("## What's new in 0.2.0\n\nLinux support.\n", encoding="utf-8")
    (root / "CHANGELOG.md").write_text(
        "# Changelog\n\n## [v0.2.0](docs/release-notes/v0.2.0.md) — 2027-01-02\n",
        encoding="utf-8",
    )
    errors = check_release(root, "0.2.0", allow_dirty=True)
    assert errors and "needs at least one section" in errors[0]

    # Once both are present and well formed, check passes cleanly
    notes.write_text(
        "## What's new in 0.2.0\n\nLinux support.\n\n### New\n\n#### Platforms\n\n- Runs on Linux.\n",
        encoding="utf-8",
    )
    assert check_release(root, "0.2.0", allow_dirty=True) == []


def test_check_flags_a_file_left_on_the_old_version(tmp_path: Path) -> None:
    root = _seed_repo(tmp_path)
    bump_version(root, "0.2.0")
    (root / "margos" / "__init__.py").write_text(
        '__version__ = "0.1.0"\n', encoding="utf-8"
    )
    errors = check_release(root, "0.2.0", allow_dirty=True)
    assert "margos/__init__.py has version 0.1.0, expected 0.2.0" in errors


def test_repo_names_one_version_everywhere() -> None:
    versions = {
        pattern.search((ROOT / rel).read_text(encoding="utf-8")).group(2)  # type: ignore[union-attr]
        for rel, pattern, _ in VERSION_PATTERNS
    }
    assert len(versions) == 1, versions
