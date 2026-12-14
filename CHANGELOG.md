# Changelog

All notable releases of **MARGoS**. Versions follow [Semantic Versioning](https://semver.org/). Detailed release notes live in [`docs/release-notes/`](docs/release-notes/) and feed [GitHub Releases](https://github.com/tombackert/margos/releases) and the [changelog website](https://tombackert.github.io/margos/changelog/).

## [Unreleased]

- **Documentation and changelog website:** The documentation now lives at [tombackert.github.io/margos](https://tombackert.github.io/margos/), with every release at [/changelog](https://tombackert.github.io/margos/changelog/) and an RSS feed.
- **Linux support:** MARGoS finds the built ARGoS plugins (`.so`) on Linux, so scenarios, environment fingerprints and the ARGoS tests work there, not only on macOS.
- **One-step ARGoS install:** `tools/install-argos.sh` builds the ARGoS version MARGoS is tested against, on Linux and macOS.
- **Port errors no longer hidden:** An invalid `ARGOS_ZMQ_PORT`, `ZOO_ZMQ_PORT` or `ZMQ_PORT` is reported and replaced by the default port instead of silently becoming port 0.
- **Correct version in bundles:** Exported bundles record the installed MARGoS version instead of always `0.1.0`.

## [v0.1.0](docs/release-notes/v0.1.0.md) — 2026-10-17

- **Five commands:** `run`, `show`, `compare`, `export` and `import` cover an experiment from first run to handoff, by name rather than path.
- **Reproducible by design:** one seed for every random source, frozen and hashed configs, integrity checks and an environment fingerprint in every run.
- **ArgosToZoo:** a PettingZoo environment that drives ARGoS 3 over ZeroMQ, with an aggregation scenario and PPO training script ready to run.
- **Comparison and bundles:** judge a run against a reference, and share it as one ZIP that imports elsewhere.

[Full release notes](docs/release-notes/v0.1.0.md) · [GitHub Release](https://github.com/tombackert/margos/releases/tag/v0.1.0)
