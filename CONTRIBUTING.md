# Contributing to MARGoS

Thanks for helping out! Bug reports, fixes, scenarios and features are all welcome.

## Where to start

- Browse issues labelled [`good first issue`](https://github.com/tombackert/margos/labels/good%20first%20issue).
- For anything bigger than a small fix, open an issue first so we can agree on the approach before you write code.

## Setup

MARGoS runs on Python 3.10+. `tools/ci.sh` needs the exact version in `.python-version` (`pyenv install "$(cat .python-version)"`).

```bash
git clone https://github.com/<you>/margos.git && cd margos
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev,ml]"
pre-commit install          # ruff lint + format on every commit
```

Tests that need the ARGoS simulator skip themselves when `argos3` is not installed.
Slow end-to-end runs are opt-in: `pytest -m slow`.

## Before you open a pull request

```bash
tools/ci.sh                 # lint (ruff, mypy) + test (pytest), exactly as CI runs them
```

Green locally means green on GitHub. `tools/ci.sh lint` or `tools/ci.sh test` runs one job; `--dirty` checks uncommitted changes too.
After changing dependencies in `pyproject.toml`, re-pin the CI environment with `tools/ci.sh lock` and commit `requirements-ci.txt`.

## Pull requests

1. Fork the repo and branch off `main`, named after the commit tag (`fix/...`, `add/...`, `docs/...`).
2. Keep each PR to one change; small PRs get reviewed and merged faster.
3. Commit subjects follow `<tag>: <short imperative summary>`, lowercase, e.g. `fix: keep seed when importing a bundle`.
   Tags: `add`, `fix`, `perf`, `refactor`, `test`, `docs`, `chore`, `style`, `remove`.
4. Add a line under `## [Unreleased]` in `CHANGELOG.md` for anything users notice.
5. Open the PR against `main` and fill in the template.

`main` is protected: every change lands through a pull request that is up to date with `main`, has green `lint` and `test` checks, and is merged with a merge commit.
On a first-time contributor's PR, CI starts once a maintainer approves the run.

## License

By contributing you agree that your contribution is licensed under the project's [LICENSE](LICENSE).
