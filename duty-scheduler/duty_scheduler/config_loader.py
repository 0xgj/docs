"""Load scheduling configuration from YAML files."""

from __future__ import annotations

from datetime import date, datetime
from pathlib import Path
from typing import Any

import yaml

from duty_scheduler.models import Person, Rules, ScheduleConfig


def _parse_date(value: str) -> date:
    return datetime.strptime(value, "%Y-%m-%d").date()


def load_config(path: Path) -> ScheduleConfig:
    """Load and validate a scheduling config from a YAML file."""
    raw: dict[str, Any] = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("Config root must be a mapping")

    team_raw = raw.get("team")
    if not team_raw:
        raise ValueError("Config must include a non-empty 'team' list")

    team: list[Person] = []
    for entry in team_raw:
        if not isinstance(entry, dict) or "name" not in entry:
            raise ValueError("Each team member must have a 'name'")
        unavailable = {
            _parse_date(d) for d in entry.get("unavailable", [])
        }
        team.append(
            Person(
                name=str(entry["name"]),
                weight=float(entry.get("weight", 1.0)),
                unavailable=unavailable,
            )
        )

    schedule = raw.get("schedule", {})
    if "start" not in schedule or "end" not in schedule:
        raise ValueError("schedule.start and schedule.end are required")

    start = _parse_date(schedule["start"])
    end = _parse_date(schedule["end"])
    if end < start:
        raise ValueError("schedule.end must be on or after schedule.start")

    rules_raw = raw.get("rules", {})
    rules = Rules(
        max_consecutive=int(rules_raw.get("max_consecutive", 2)),
        max_per_person_per_month=rules_raw.get("max_per_person_per_month"),
        balance=bool(rules_raw.get("balance", True)),
        slots_per_day=int(rules_raw.get("slots_per_day", 1)),
    )
    if rules.max_consecutive < 1:
        raise ValueError("rules.max_consecutive must be at least 1")
    if rules.slots_per_day < 1:
        raise ValueError("rules.slots_per_day must be at least 1")

    holidays = {_parse_date(d) for d in raw.get("holidays", [])}
    seed = int(raw.get("seed", 42))

    return ScheduleConfig(
        team=team,
        start=start,
        end=end,
        rules=rules,
        seed=seed,
        holidays=holidays,
    )
