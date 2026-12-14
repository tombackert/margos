#!/usr/bin/env bash
# Builds and installs the ARGoS 3 simulator that MARGoS is tested against,
# from source at a pinned commit, without GUI or documentation.
#
#   tools/install-argos.sh [PREFIX]     default PREFIX: /usr/local (uses sudo if not writable)
#
# CI caches PREFIX keyed on this file, so changing ARGOS_COMMIT rebuilds it.
# Build needs: git, cmake, a C++17 compiler. Optional: FreeImage, Lua >= 5.3.
set -euo pipefail

# ilpincy/argos3 master of 2026-10-05: the 3.0.0-beta59 release plus later fixes
ARGOS_COMMIT=1d5ca3389e1066a1ae8ab0e4c54cc3bc7f85a339
PREFIX=${1:-/usr/local}

src=$(mktemp -d)
trap 'rm -rf "$src"' EXIT
git -C "$src" init --quiet
git -C "$src" fetch --quiet --depth 1 https://github.com/ilpincy/argos3.git "$ARGOS_COMMIT"
git -C "$src" checkout --quiet FETCH_HEAD

# A shallow fetch has no tags for ARGoS to read its version from: set it
cmake -S "$src/src" -B "$src/build" \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX="$PREFIX" \
    -DARGOS_DOCUMENTATION=OFF \
    -DARGOS_INSTALL_LDSOCONF=OFF \
    -DARGOS_BUILD_NATIVE=OFF \
    -DARGOS_FORCE_NO_QTOPENGL=ON \
    -DCPACK_PACKAGE_VERSION_MAJOR=3 \
    -DCPACK_PACKAGE_VERSION_MINOR=0 \
    -DCPACK_PACKAGE_VERSION_PATCH=0 \
    -DCPACK_PACKAGE_RELEASE=beta59
cmake --build "$src/build" --parallel "$(getconf _NPROCESSORS_ONLN)"

mkdir -p "$PREFIX" 2>/dev/null || true
if [[ -w "$PREFIX" ]]; then
    cmake --install "$src/build"
else
    sudo cmake --install "$src/build"
fi
echo "ARGoS $ARGOS_COMMIT installed in $PREFIX"
