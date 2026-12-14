# AGENTS.md

Instructions for AI coding agents working in this repository. Humans: see [CONTRIBUTING.md](CONTRIBUTING.md).

MARGoS is an open-source CLI for reproducible multi-agent RL experiments: ARGoS 3 (swarm-robotics simulation) and Ray RLlib (PPO on PyTorch), bridged by ArgosToZoo, a PettingZoo environment over ZeroMQ.
It started as the research prototype of a Bachelor's thesis and is now developed into a tool researchers use day to day. Reproducibility is the product: every change must keep runs reproducible and shareable.

## Layout

- `margos/`: the package. `cli.py` (Typer), `config/` (pydantic schema, loading, hashing), `orchestrator/` (runs training scripts), `logging/` (RLlib callbacks), `analysis/` (reports, run comparison), `export/` (bundles), `argos_zoo/` (PettingZoo env, ZeroMQ client), `utils/` (errors, seeds, fingerprint, progress).
- `argos_plugins/`: C++ controller and loop functions for ARGoS.
- `experiments/`: `configs/*.yaml`, `scenarios/*.argos`, `training/*.py`.
- `tests/`, `tools/ci.sh`, `docs/` (user docs in `docs/index.html`; the thesis design notes are background, not a spec).

## Setup

```bash
pip install -e ".[dev,ml]"
pre-commit install
margos --help       # also: m (short alias)
```

## Checks

- `tools/ci.sh` runs `lint` (ruff, mypy), `test` (pytest), `build` (C++ plugins with -Werror, clang-format, clang-tidy) and `integration` (bridge against real ARGoS) as CI does. Run it before every push.
- It checks committed `HEAD` only; `--dirty` checks the working tree. `tools/ci.sh lint test` runs only those jobs; `build` and `integration` need ARGoS from `tools/install-argos.sh`.
- It needs the exact Python in `.python-version`: `pyenv install "$(cat .python-version)"` if missing.
- After changing dependencies in `pyproject.toml`, run `tools/ci.sh lock` and commit `requirements-ci.txt`.
- Tests marked `argos` skip without ARGoS (CI's integration job fails instead); `tools/ci.sh slow` runs the nightly end-to-end runs.

## Git and PRs

- Never commit to `main`. It accepts only PRs that are up to date with `main` and have green `lint` and `test`.
- Work on a branch off `main` named `<tag>/<topic>` (e.g. `fix/bundle-seed`) and open a PR using the template.
- PRs are merged with a merge commit, so every commit stays in history: keep each one meaningful.
- Commit subject: `<tag>: <imperative summary>`, lowercase. Tags: `add`, `fix`, `perf`, `refactor`, `test`, `docs`, `chore`, `style`, `remove`.
- User-facing changes: add a line under `## [Unreleased]` in `CHANGELOG.md`.

## Conventions

- **Names, not paths:** users pass names and MARGoS resolves them (`margos run exp_v1` → `experiments/configs/exp_v1.yaml`, `margos export <run>` → `bundles/<run>.zip`). Paths stay possible as overrides.
- **Errors** are `MargosError` subclasses (`margos/utils/errors.py`), shown as below; `--verbose` adds the traceback.
  ```
  Error: Config file not found
    Path: experiments/configs/nonexistent.yaml
    Fix: Create the config file or check the experiment name
  ```
- **Training scripts** export `main(config: dict, callbacks: list, output_dir: str)`, optionally with a `progress` keyword; the orchestrator imports them dynamically. Hyperparameters live in the script; the config only references scenario and script.
- **A run** writes `results/<name>_<YYYYMMDD-HHMMSS>/` with the frozen `config.yaml`, `config_hash.txt`, `config_integrity.yaml`, `env_fingerprint.yaml`, `logs/metrics.jsonl`, `checkpoints/` and `tensorboard/`.
- **Compatibility:** configs, run directories and bundles made by earlier versions must still load, compare and import. A format change needs a migration path and a CHANGELOG entry.
- Seeds go through `margos/utils/seeds.py`; anything that adds randomness must be seeded from the experiment seed.
- **Bridge:** Python and the C++ loop functions speak `compact_v1` over ZeroMQ, pinned by `tests/contract/compact_v1.json`. Change the contract and both sides in one PR.
- **C++** follows `argos_plugins/.clang-format` and `.clang-tidy`; `argos_plugins/common/json.hpp` is vendored and never edited.

## Working style

- State assumptions and surface tradeoffs before changing code; ask when a request has more than one reasonable reading.
- Prefer the simplest change that solves the problem; no speculative options or abstractions.
- Keep diffs surgical: every changed line traces to the task. Mention unrelated problems instead of fixing them on the side.
- New behaviour comes with a test; a fix comes with a test that failed before it.
