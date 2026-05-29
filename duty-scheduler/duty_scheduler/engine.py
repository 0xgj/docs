"""Core duty scheduling algorithm."""

from __future__ import annotations

import random
from calendar import monthrange
from collections import defaultdict
from datetime import date, timedelta
from typing import Optional

from duty_scheduler.models import Person, ScheduleConfig, ScheduleResult, ShiftAssignment

WEEKDAY_ZH = ("周一", "周二", "周三", "周四", "周五", "周六", "周日")


def iter_dates(start: date, end: date):
    """Yield each calendar day from start through end inclusive."""
    current = start
    while current <= end:
        yield current
        current += timedelta(days=1)


def _month_key(d: date) -> tuple[int, int]:
    return (d.year, d.month)


def _consecutive_run(person: str, history: list[ShiftAssignment]) -> int:
    run = 0
    for assignment in reversed(history):
        if assignment.person != person:
            break
        run += 1
    return run


def _count_in_month(person: str, day: date, history: list[ShiftAssignment]) -> int:
    key = _month_key(day)
    return sum(1 for a in history if a.person == person and _month_key(a.day) == key)


def _effective_load(count: int, weight: float) -> float:
    if weight <= 0:
        raise ValueError("Person weight must be positive")
    return count / weight


def _is_eligible(
    person: Person,
    day: date,
    rules,
    history: list[ShiftAssignment],
) -> bool:
    if day in person.unavailable:
        return False
    if _consecutive_run(person.name, history) >= rules.max_consecutive:
        return False
    if rules.max_per_person_per_month is not None:
        if _count_in_month(person.name, day, history) >= rules.max_per_person_per_month:
            return False
    return True


def _pick_person(
    team: list[Person],
    day: date,
    rules,
    history: list[ShiftAssignment],
    counts: dict[str, int],
    rng: random.Random,
) -> Optional[Person]:
    eligible = [p for p in team if _is_eligible(p, day, rules, history)]
    if not eligible:
        return None

    if rules.balance:
        min_load = min(_effective_load(counts[p.name], p.weight) for p in eligible)
        eligible = [
            p
            for p in eligible
            if abs(_effective_load(counts[p.name], p.weight) - min_load) < 1e-9
        ]

    rng.shuffle(eligible)
    eligible.sort(key=lambda p: p.name)
    return eligible[0]


def generate_schedule(config: ScheduleConfig) -> ScheduleResult:
    """
    Build a duty roster for the configured date range.

    Assigns one person per slot per day using greedy fair selection with
    hard constraints (unavailable dates, max consecutive days, monthly cap).
    """
    if not config.team:
        raise ValueError("Team must not be empty")

    rng = random.Random(config.seed)
    history: list[ShiftAssignment] = []
    counts: dict[str, int] = defaultdict(int)
    weekend_counts: dict[str, int] = defaultdict(int)
    holiday_counts: dict[str, int] = defaultdict(int)

    for day in iter_dates(config.start, config.end):
        for slot in range(config.rules.slots_per_day):
            chosen = _pick_person(
                config.team, day, config.rules, history, counts, rng
            )
            if chosen is None:
                raise RuntimeError(
                    f"No eligible person for {day.isoformat()} slot {slot}. "
                    "Relax constraints, add staff, or shorten the range."
                )
            assignment = ShiftAssignment(day=day, person=chosen.name, slot=slot)
            history.append(assignment)
            counts[chosen.name] += 1
            if day.weekday() >= 5:
                weekend_counts[chosen.name] += 1
            if day in config.holidays:
                holiday_counts[chosen.name] += 1

    return ScheduleResult(
        assignments=history,
        counts=dict(counts),
        weekend_counts=dict(weekend_counts),
        holiday_counts=dict(holiday_counts),
    )


def weekday_label(day: date) -> str:
    """Return Chinese weekday label for a date."""
    return WEEKDAY_ZH[day.weekday()]
