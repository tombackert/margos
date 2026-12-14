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

For the C++ plugins and everything that talks to the simulator, install the ARGoS version CI uses
(needs cmake, a C++17 compiler and cppzmq):

```bash
tools/install-argos.sh      # into /usr/local; pass a prefix to install elsewhere
```

Tests that need ARGoS (marked `argos`) skip themselves without it, so Python-only changes work without ARGoS.

## Before you open a pull request

```bash
tools/ci.sh                 # every CI job, exactly as GitHub runs them
```

| Job | Checks |
|---|---|
| `lint` | ruff check, ruff format, mypy |
| `test` | pytest, including the bridge contract (`tests/contract/`) against a fake simulator |
| `build` | the C++ plugins with `-Wall -Wextra -Werror`, clang-format, clang-tidy |
| `integration` | the Python ↔ C++ bridge and `run` → `export` → `import` against a real ARGoS |
| `slow` | nightly only: full training runs and same-seed reproducibility via `margos compare` |

Green locally means green on GitHub. `tools/ci.sh lint test` runs only those jobs (enough without ARGoS); `--dirty` checks uncommitted changes too.
Changing the wire format between Python and C++ means changing `tests/contract/compact_v1.json` and both sides together.
After changing dependencies in `pyproject.toml`, re-pin the CI environment with `tools/ci.sh lock` and commit `requirements-ci.txt`.

## Pull requests

1. Fork the repo and branch off `main`, named after the commit tag (`fix/...`, `add/...`, `docs/...`).
2. Keep each PR to one change; small PRs get reviewed and merged faster.
3. Commit subjects follow `<tag>: <short imperative summary>`, lowercase, e.g. `fix: keep seed when importing a bundle`.
   Tags: `add`, `fix`, `perf`, `refactor`, `test`, `docs`, `chore`, `style`, `remove`.
4. Add a line under `## [Unreleased]` in `CHANGELOG.md` for anything users notice, written for them:
   `- **Short lead-in:** what changed and why it matters.` Internal changes (refactoring, CI, tests) need none.
5. Open the PR against `main` and fill in the template.

`main` is protected: every change lands through a pull request that is up to date with `main`, has green `lint` and `test` checks, and is merged with a merge commit.
On a first-time contributor's PR, CI starts once a maintainer approves the run.

## Releases

Maintainers cut releases as described in [docs/releasing.md](docs/releasing.md): release notes in `docs/release-notes/`, a version bump with `tools/release.py`, and a `vX.Y.Z` tag that publishes the GitHub Release. Every release appears on the [changelog website](https://tombackert.github.io/margos/changelog/).

## License

By contributing you agree that your contribution is licensed under the project's [LICENSE](LICENSE).
