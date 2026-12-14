# Changelog

All notable changes to MARGoS are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/).

## [Unreleased]

- An invalid `ARGOS_ZMQ_PORT`/`ZOO_ZMQ_PORT`/`ZMQ_PORT` is now reported and replaced by the default port instead of silently becoming port 0.
- Linux: MARGoS finds the built ARGoS plugins (`.so`), so scenarios, environment fingerprints and the ARGoS tests work there, not only on macOS.

## [0.1.0]

- First public version: the `run`, `report`, `compare`, `export` and `import` workflow described in the paper.
