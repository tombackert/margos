"""Smoke test of the whole product: margos run -> export -> import on a real ARGoS.

Short (2 training iterations) so it fits the integration job; the full
end-to-end and reproducibility checks are the slow tests in
tests/test_e2e_aggregation.py.
"""

import shutil
from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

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
