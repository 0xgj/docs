"""Export schedules to CSV files."""

from __future__ import annotations

import csv
from pathlib import Path

from duty_scheduler.engine import weekday_label
from duty_scheduler.models import ScheduleConfig, ScheduleResult


def write_schedule_csv(path: Path, config: ScheduleConfig, result: ScheduleResult) -> None:
    """Write the day-by-day duty roster to a CSV file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["date", "weekday", "slot", "on_duty", "is_weekend", "is_holiday", "note"])
        for assignment in result.assignments:
            day = assignment.day
            writer.writerow(
                [
                    day.isoformat(),
                    weekday_label(day),
                    assignment.slot,
                    assignment.person,
                    "yes" if day.weekday() >= 5 else "no",
                    "yes" if day in config.holidays else "no",
                    assignment.note,
                ]
            )


def write_summary_csv(path: Path, config: ScheduleConfig, result: ScheduleResult) -> None:
    """Write per-person shift statistics to a CSV file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    names = sorted({p.name for p in config.team})
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["person", "total_shifts", "weekend_shifts", "holiday_shifts", "weight"])
        weight_by_name = {p.name: p.weight for p in config.team}
        for name in names:
            writer.writerow(
                [
                    name,
                    result.counts.get(name, 0),
                    result.weekend_counts.get(name, 0),
                    result.holiday_counts.get(name, 0),
                    weight_by_name.get(name, 1.0),
                ]
            )
