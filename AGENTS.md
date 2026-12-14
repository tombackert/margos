# AGENTS.md

Instructions for AI coding agents working in this repository. Humans: see [CONTRIBUTING.md](CONTRIBUTING.md).

CLI for reproducible multi-agent RL experiments: ARGoS 3 and Ray RLlib, bridged over ZeroMQ. Package in `margos/`, C++ ARGoS plugins in `argos_plugins/`, experiments in `experiments/`, tests in `tests/`, tooling in `tools/`, docs in `docs/` (site source `docs/index.html`; the other Markdown files there are thesis research notes, not a spec).

## Setup

```bash
pip install -e ".[dev,ml]"
pre-commit install
tools/install-argos.sh   # ARGoS, for the C++ plugins and the argos tests
margos --help            # also: m
```

## Checks

- `tools/ci.sh` runs `lint` (ruff, mypy), `test` (pytest), `build` (C++ plugins, clang-format, clang-tidy) and `integration` (against real ARGoS) as CI does. Run it before every push.
- It checks committed `HEAD` only; `--dirty` checks the working tree. `tools/ci.sh lint test` runs only those jobs (no ARGoS needed); `slow` runs the nightly end-to-end runs.
- It needs the exact Python in `.python-version`: `pyenv install "$(cat .python-version)"` if missing.
- After changing dependencies in `pyproject.toml`, run `tools/ci.sh lock` and commit `requirements-ci.txt`.

## Git and PRs

- Never commit to `main`. It accepts only PRs that are up to date with `main` and have green `lint` and `test`.
- Work on a branch off `main` named `<tag>/<topic>` (e.g. `fix/bundle-seed`) and open a PR using the template.
- PRs are merged with a merge commit, so every commit stays in history: keep each one meaningful.
- Commit subject: `<tag>: <imperative summary>`, lowercase. Tags: `add`, `fix`, `perf`, `refactor`, `test`, `docs`, `chore`, `style`, `remove`.
- User-facing changes: add a line under `## [Unreleased]` in `CHANGELOG.md` (`- **Lead-in:** text`).
- Releases: follow [docs/releasing.md](docs/releasing.md).

## Rules

- Runs stay reproducible: seed all randomness from the experiment seed via `margos/utils/seeds.py`.
- Configs, run directories and bundles of earlier versions must still load, compare and import; a format change needs a migration and a CHANGELOG line.
- `tests/contract/compact_v1.json` pins the Python ↔ C++ protocol: change it and both sides in one PR.
- Errors are `MargosError` subclasses (`margos/utils/errors.py`) with a fix hint.
- `argos_plugins/common/json.hpp` is vendored: never edit it.
