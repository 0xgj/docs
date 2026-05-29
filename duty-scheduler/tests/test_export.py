"""Tests for CSV export."""

from datetime import date
from pathlib import Path

from duty_scheduler.config_loader import load_config
from duty_scheduler.engine import generate_schedule
from duty_scheduler.export import write_schedule_csv, write_summary_csv


def test_export_writes_files(tmp_path: Path):
    config_path = Path(__file__).resolve().parents[1] / "config.example.yaml"
    config = load_config(config_path)
    config = type(config)(
        team=config.team,
        start=date(2026, 6, 1),
        end=date(2026, 6, 7),
        rules=config.rules,
        seed=0,
        holidays=config.holidays,
    )
    result = generate_schedule(config)
    out = tmp_path / "out"
    write_schedule_csv(out / "schedule.csv", config, result)
    write_summary_csv(out / "summary.csv", config, result)
    assert (out / "schedule.csv").read_text(encoding="utf-8-sig").startswith("date,")
    assert "person," in (out / "summary.csv").read_text(encoding="utf-8-sig")
