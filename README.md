<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/margos-logo-dark.svg">
  <img src="docs/assets/margos-logo.svg" alt="MARGoS" width="440">
</picture>

<p><strong>Research infrastructure for reproducible Multi-Agent Reinforcement Learning experiments.</strong></p>

<p>
  <a href="https://github.com/tombackert/margos/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/tombackert/margos/actions/workflows/ci.yml/badge.svg"></a>
  <a href="https://github.com/tombackert/margos/actions/workflows/nightly.yml"><img alt="Nightly" src="https://github.com/tombackert/margos/actions/workflows/nightly.yml/badge.svg"></a>
  <img alt="Python" src="https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img alt="RL" src="https://img.shields.io/badge/RL-Ray%20RLlib%20%C2%B7%20PyTorch-EE4C2C">
  <img alt="Simulator" src="https://img.shields.io/badge/simulator-ARGoS%203-4f46e5">
  <img alt="Status" src="https://img.shields.io/badge/status-research%20MVP-7c3aed">
  <img alt="License" src="https://img.shields.io/badge/license-MIT-22c55e">
  <a href="https://doi.org/10.1007/978-3-032-40421-3_24"><img alt="DOI" src="https://img.shields.io/badge/DOI-10.1007%2F978--3--032--40421--3__24-0A6EBD"></a>
  <a href="https://arxiv.org/abs/2610.13772"><img alt="arXiv" src="https://img.shields.io/badge/arXiv-2610.13772-B31B1B"></a>
</p>

<p>
  <a href="https://tombackert.github.io/margos/"><b>📖 Read the Documentation</b></a>
  &nbsp;·&nbsp;
  <a href="https://tombackert.github.io/margos/changelog/">Changelog</a>
  &nbsp;·&nbsp;
  <a href="#quickstart">Quickstart</a>
  &nbsp;·&nbsp;
  <a href="#architecture">Architecture</a>
  &nbsp;·&nbsp;
  <a href="#paper">Paper</a>
</p>

</div>

## Overview

<img src="docs/assets/aggregation-demo.gif" alt="Foot-bots aggregating in the ARGoS 3 simulator (sped up 3×)" title="Foot-bots aggregating in ARGoS 3 (sped up 3×)" align="right" width="340">

A typical MARL workflow is fragmented across a simulator, an RL framework, ad-hoc training scripts, manual seeding, scattered logs, and hand-built archives for sharing results. **MARGoS** unifies that workflow behind five commands: you provide *names*, and MARGoS resolves paths, freezes configuration, captures the environment, propagates seeds, logs metrics, and packages each run into an exportable bundle for sharing, replay, and verification between prepared environments.

It is built on **ARGoS 3** (swarm-robotics simulation) and **Ray RLlib** (PPO on PyTorch), connected by **ArgosToZoo**, a PettingZoo environment that bridges the two over ZeroMQ.

<br clear="right">

| Capability | What it gives you |
|---|---|
| **Run** | One command loads a config, seeds every RNG, launches the simulator, and trains with live metrics |
| **Reproduce** | Centralized seeding, config hashing, integrity checks, and an environment fingerprint |
| **Compare** | Validate a run against a reference for handoff success and strict reproducibility |
| **Share** | Export a run to a single portable ZIP and import it elsewhere with an environment diff |

## Paper

**MARGoS: A Configuration-Driven Platform for Reproducible MARL Experiments in ARGoS**<br>
Tom Philipp Backert, Mohammad D. Soorati, Javad Ghofrani<br>
VARIABILITY 2026, Project Showcase Track · Limassol, Cyprus<br>
*Software and Systems Reuse, Product Lines, and Configuration – VARIABILITY 2026 Satellite Events*,
LNCS 17104, pp. 251–261, Springer, 2027 · DOI: [10.1007/978-3-032-40421-3_24](https://doi.org/10.1007/978-3-032-40421-3_24)<br>
Preprint (submitted version): [arXiv:2610.13772](https://arxiv.org/abs/2610.13772)<br>
Accepted manuscript and talk slides: [tombackert.pro/research/margos](https://www.tombackert.pro/research/margos/)

The paper describes the research questions, the five-dimension evaluation (architecture, efficiency,
reproducibility, usability, collaboration), and its limits. Reproducibility was evaluated on the same
hardware (macOS, CPU-only); cross-hardware and cross-lab reproduction remain open.

## Documentation

📖 **The complete software documentation lives at [tombackert.github.io/margos](https://tombackert.github.io/margos/)**, built from
[`docs/index.html`](docs/index.html): architecture, the CLI, configuration, reproducibility, the ArgosToZoo
bridge, training scripts, logging, analysis, export/import, testing and CI.

What changed in each version: [changelog](https://tombackert.github.io/margos/changelog/) · [`CHANGELOG.md`](CHANGELOG.md).

## Installation

```bash
# core CLI
pip install -e .

# full ML / simulation stack (RLlib, PyTorch, PettingZoo, ZeroMQ, …)
pip install -e ".[ml]"
```

Running training also requires **ARGoS 3** and two compiled C++ plugins (needs cmake, a C++17 compiler and cppzmq):

```bash
tools/install-argos.sh   # the ARGoS version MARGoS is tested against, into /usr/local
cd argos_plugins && mkdir -p build && cd build
cmake .. && make -j4
```

See the [Installation & Setup](https://tombackert.github.io/margos/#install) docs for prerequisites and platform notes.

## Quickstart

```bash
# Run an experiment (resolves experiments/configs/<name>.yaml)
margos run aggregation_v1
m r aggregation_v1          # short alias

# Show configs, results, imported runs, and bundles
margos show
m s results

# Compare two runs for reproducibility
margos compare run_a run_b
m c                         # pick both runs interactively

# Export a run as a portable bundle, then import it elsewhere
margos export run_a         # -> bundles/run_a.zip
margos import bundles/run_a.zip
```

Every command accepts `--help`; a global `--verbose / -v` prints full tracebacks.

| Command | Alias | Purpose |
|---|---|---|
| `margos run` | `m r` | Run an experiment from a config file |
| `margos show` | `m s` | List configs, results, imported runs, and bundles |
| `margos compare` | `m c` | Compare two runs for reproducibility / handoff |
| `margos export` | `m e` | Package a run into a shareable bundle |
| `margos import` | `m i` | Unpack a bundle and check the environment |

## Architecture

```
Command-Line Interface · Typer (margos / m)
        │
        ├─ Config System ─┐
        ├─ Orchestrator ──┤   shared store:  results/
        ├─ Analysis ──────┤   (frozen config · hashes · fingerprint ·
        └─ Export/Import ─┘    metrics.jsonl · checkpoints)
        │
        └─ run ▶ Training Script ▶ Ray RLlib (PPO) ▶ ArgosToZoo ──ZeroMQ── ARGoS 3 (C++ plugins)
```

A thin CLI drives four core subsystems over a single artifact store; the orchestrator invokes the
simulation stack. Full diagrams and rationale are in the
[Architecture](https://tombackert.github.io/margos/#architecture) docs.

## Repository layout

```
margos/         Python package (cli, config, orchestrator, logging,
                analysis, export, argos_zoo, utils)
argos_plugins/  ARGoS C++ controller + loop-functions plugins
experiments/    configs/ · scenarios/ · training/ · imported/
results/        timestamped run outputs
bundles/        exported .zip bundles
tests/          pytest suite (slow e2e tests opt-in)
tools/          ci.sh, install-argos.sh, release and changelog tooling
docs/           documentation (docs/index.html), release notes
```

## Development

```bash
pip install -e ".[dev,ml]"
pre-commit install  # ruff lint + format on every commit
tools/ci.sh         # lint, test, build (C++), integration (ARGoS), exactly as CI runs them
tools/ci.sh slow    # nightly end-to-end and reproducibility runs
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for the branch and pull request workflow and
[docs/releasing.md](docs/releasing.md) for releases.

## Citation

If you use MARGoS in your research, please cite the paper:

```bibtex
@inproceedings{backert2027margos,
  author    = {Backert, Tom Philipp and Soorati, Mohammad D. and Ghofrani, Javad},
  editor    = {Perrouin, Gilles and Berger, Thorsten and Papadopoulos, George A. and Schaefer, Ina and Fortz, Sophie},
  title     = {{MARGoS}: A Configuration-Driven Platform for Reproducible {MARL} Experiments in {ARGoS}},
  booktitle = {Software and Systems Reuse, Product Lines, and Configuration -- VARIABILITY 2026 Satellite Events},
  series    = {Lecture Notes in Computer Science},
  volume    = {17104},
  pages     = {251--261},
  publisher = {Springer Nature Switzerland},
  address   = {Cham},
  year      = {2027},
  isbn      = {978-3-032-40421-3},
  doi       = {10.1007/978-3-032-40421-3_24}
}
```

## License

MIT

---

<div align="center">
<sub>MARGoS is research infrastructure built for a small-scale research project. The research questions,
hypotheses, and evaluation protocol are described in the <a href="#paper">accompanying paper</a>; this repository documents the software.</sub>
</div>
