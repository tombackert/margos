# Releasing MARGoS

MARGoS follows [Semantic Versioning](https://semver.org/) (`vMAJOR.MINOR.PATCH`). A release is cut for what users notice, not for every merged pull request.

## When to release

| Change | Release? | Bump | Examples |
| --- | --- | --- | --- |
| A bug that breaks runs, results or installs | **Now** | `PATCH` | A crash in `margos run`, a wrong comparison verdict, a plugin that no longer builds |
| New user-facing capability or a visibly better workflow | **Yes** | `MINOR` | A new command or scenario, Linux support, faster runs |
| A change that breaks configs, run directories, bundles or the `compact_v1` bridge for existing users | **Yes** | `MAJOR` (`MINOR` while on `0.x`) | A new config schema without migration, a new bridge protocol |
| Refactoring, CI, tests, tooling or docs only | **No** | none | Rides along with the next release |

- **`main` stays releasable:** every change, release preparation included, lands through a pull request with green CI.
- **Changes collect under `## [Unreleased]`** in [`CHANGELOG.md`](../CHANGELOG.md), one bullet per user-facing change, added in the pull request that makes it.
- **One source of truth per release:** `docs/release-notes/vX.Y.Z.md` feeds the GitHub Release (`.github/workflows/release.yml`) and the [changelog website](https://tombackert.github.io/margos/changelog/) (`.github/workflows/pages.yml`, built by `tools/changelog_page.py`).
- **Compatibility first:** configs, run directories and bundles of earlier versions must still load, compare and import. A release that changes a format says how to migrate in its notes.

## Checklist

1. **Branch off `main`:**
   ```bash
   git checkout main && git pull
   git checkout -b release/X.Y.Z
   ```
2. **Write the release notes** in `docs/release-notes/vX.Y.Z.md`, for researchers who use MARGoS, not for its developers:
   ```markdown
   ## What's new in X.Y.Z

   <One summary paragraph: what this release means for someone running experiments.>

   ### New

   #### CLI

   - **Short lead-in:** One change per bullet.

   ### Improvements

   ### Fixes

   ### Developers
   ```
   Use only the sections that apply, in this order. `#### <Area>` headings split a long section; use these names: CLI, Configuration, Reproducibility, Training, Simulation, Bridge, Analysis, Sharing, Platforms, Documentation, and under Developers: Architecture, Tooling, CI.
   Preview the page with `python tools/changelog_page.py --open`.
3. **Update the changelog:** move the `## [Unreleased]` bullets into a new `## [vX.Y.Z](docs/release-notes/vX.Y.Z.md) — YYYY-MM-DD` section, keep `## [Unreleased]` empty above it, and end the section with the links line the earlier releases have.
4. **Bump the version and check:**
   ```bash
   python tools/release.py --bump X.Y.Z
   python tools/release.py --check X.Y.Z --allow-dirty
   ```
   `--bump` sets the version in `pyproject.toml`, `margos/__init__.py` and `docs/index.html`; `--check` also checks the notes' shape and the changelog heading.
5. **Run CI, commit and open the pull request:**
   ```bash
   tools/ci.sh --dirty
   git commit -am "chore: prepare release X.Y.Z"
   tools/ci.sh
   git push -u origin release/X.Y.Z
   gh pr create --base main --title "chore: release X.Y.Z" --body-file docs/release-notes/vX.Y.Z.md
   ```
   Merge it once CI is green. Merging publishes the changelog website; only the tag publishes the release.
6. **Tag the merge commit and push the tag:**
   ```bash
   git checkout main && git pull
   python tools/release.py --check X.Y.Z
   git tag -a vX.Y.Z -m "MARGoS X.Y.Z"
   git push origin vX.Y.Z
   ```
   The tag runs `.github/workflows/release.yml`: it checks the release again, builds the wheel and source archive, and publishes the GitHub Release with the notes.
