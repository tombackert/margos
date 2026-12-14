"""Smoke test of the whole product: margos run -> export -> import on a real ARGoS.

The first test is short (2 training iterations) so it fits the integration
job; the slow one, like tests/test_e2e_aggregation.py, runs nightly.
"""

import shutil
from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from margos.analysis.compare import compare_runs
from margos.cli import app

REPO_ROOT = Path(__file__).parent.parent
runner = CliRunner()


@pytest.mark.argos
def test_run_export_import(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    shutil.copytree(REPO_ROOT / "experiments", tmp_path / "experiments")
    config_path = tmp_path / "experiments" / "configs" / "aggregation_smoke.yaml"
    config = yaml.safe_load(config_path.read_text())
    config["training"]["iterations"] = 2
    config["output"]["dir"] = str(tmp_path / "results")
    config_path.write_text(yaml.dump(config))
    # export and import resolve bundles/ and experiments/imported/ from here
    monkeypatch.chdir(tmp_path)

    result = runner.invoke(app, ["run", str(config_path)], catch_exceptions=False)
    assert result.exit_code == 0, result.stdout
    (run_dir,) = (tmp_path / "results").glob("aggregation_smoke_*")
    metrics = (run_dir / "logs" / "metrics.jsonl").read_text().splitlines()
    assert len(metrics) == 2

    bundle = tmp_path / "bundles" / f"{run_dir.name}.zip"
    result = runner.invoke(app, ["export", str(run_dir), "--output", str(bundle)])
    assert result.exit_code == 0, result.stdout
    assert bundle.exists()

    result = runner.invoke(app, ["import", str(bundle)])
    assert result.exit_code == 0, result.stdout
    imported = tmp_path / "experiments" / "imported" / run_dir.name
    assert (imported / "config.yaml").exists()
    assert (imported / "logs" / "metrics.jsonl").read_text().splitlines() == metrics


@pytest.mark.argos
@pytest.mark.slow
def test_same_seed_runs_pass_margos_compare(tmp_path: Path) -> None:
    """Two runs of one config are strictly reproducible by margos compare's own verdict."""
    shutil.copytree(REPO_ROOT / "experiments", tmp_path / "experiments")
    config_path = tmp_path / "experiments" / "configs" / "aggregation_smoke.yaml"
    config = yaml.safe_load(config_path.read_text())
    config["output"]["dir"] = str(tmp_path / "results")
    config_path.write_text(yaml.dump(config))

    for _ in range(2):
        result = runner.invoke(app, ["run", str(config_path)], catch_exceptions=False)
        assert result.exit_code == 0, result.stdout
    first, second = sorted((tmp_path / "results").glob("aggregation_smoke_*"))

    result = runner.invoke(app, ["compare", str(second), str(first)])
    assert result.exit_code == 0, result.stdout
    comparison = compare_runs(str(second), str(first))
    assert comparison["handoff_pass"], comparison
    assert comparison["repro_pass"], comparison
