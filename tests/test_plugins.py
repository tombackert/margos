"""Tests for the ARGoS plugin library locations."""

import importlib
import sys
from pathlib import Path

import pytest

import margos.utils.plugins as plugins


@pytest.mark.parametrize(
    ("platform", "suffix"), [("darwin", ".dylib"), ("linux", ".so")]
)
def test_plugin_paths_use_the_platform_library_suffix(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, platform: str, suffix: str
) -> None:
    monkeypatch.setattr(sys, "platform", platform)
    try:
        controller, loop_fn = importlib.reload(plugins).plugin_paths(tmp_path)
    finally:
        monkeypatch.undo()
        importlib.reload(plugins)

    build = tmp_path / "argos_plugins" / "build"
    assert controller == build / "controllers" / f"libmy_ipc_controller{suffix}"
    assert loop_fn == build / "loop_functions" / f"libzoo_loop_functions{suffix}"
