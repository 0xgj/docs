"""Tests for YAML config loading."""

from datetime import date
from pathlib import Path

import pytest

from duty_scheduler.config_loader import load_config


def test_load_example_config(tmp_path: Path):
    text = """
team:
  - name: 张三
    unavailable: ["2026-06-19"]
schedule:
  start: "2026-06-01"
  end: "2026-06-07"
rules:
  max_consecutive: 2
holidays:
  - "2026-06-19"
seed: 7
"""
    path = tmp_path / "cfg.yaml"
    path.write_text(text, encoding="utf-8")
    config = load_config(path)
    assert config.team[0].name == "张三"
    assert date(2026, 6, 19) in config.team[0].unavailable
    assert config.start == date(2026, 6, 1)
    assert config.seed == 7


def test_missing_team_raises(tmp_path: Path):
    path = tmp_path / "bad.yaml"
    path.write_text("schedule:\n  start: '2026-01-01'\n  end: '2026-01-02'\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_config(path)
