"""Data models for duty scheduling."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Optional


@dataclass
class Person:
    """A team member who can be assigned to duty."""

    name: str
    weight: float = 1.0
    unavailable: set[date] = field(default_factory=set)


@dataclass
class Rules:
    """Hard and soft scheduling constraints."""

    max_consecutive: int = 2
    max_per_person_per_month: Optional[int] = None
    balance: bool = True
    slots_per_day: int = 1


@dataclass
class ScheduleConfig:
    """Full input for one scheduling run."""

    team: list[Person]
    start: date
    end: date
    rules: Rules = field(default_factory=Rules)
    seed: int = 42
    holidays: set[date] = field(default_factory=set)


@dataclass
class ShiftAssignment:
    """One duty slot on a calendar day."""

    day: date
    person: str
    slot: int = 0
    note: str = ""


@dataclass
class ScheduleResult:
    """Generated schedule plus per-person statistics."""

    assignments: list[ShiftAssignment]
    counts: dict[str, int]
    weekend_counts: dict[str, int]
    holiday_counts: dict[str, int]
