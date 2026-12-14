"""Locations of the ARGoS plugin libraries built from argos_plugins/."""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
# CMake names shared libraries libX.dylib on macOS and libX.so on Linux
LIBRARY_SUFFIX = ".dylib" if sys.platform == "darwin" else ".so"


def plugin_paths(repo_root: Path = REPO_ROOT) -> tuple[Path, Path]:
    """Return (controller, loop_functions) library paths under argos_plugins/build."""
    build = repo_root / "argos_plugins" / "build"
    return (
        build / "controllers" / f"libmy_ipc_controller{LIBRARY_SUFFIX}",
        build / "loop_functions" / f"libzoo_loop_functions{LIBRARY_SUFFIX}",
    )
