"""Tests for scheduling engine."""

from datetime import date

import pytest

from duty_scheduler.engine import generate_schedule, iter_dates, weekday_label
from duty_scheduler.models import Person, Rules, ScheduleConfig


def test_iter_dates_inclusive():
    days = list(iter_dates(date(2026, 6, 1), date(2026, 6, 3)))
    assert days == [date(2026, 6, 1), date(2026, 6, 2), date(2026, 6, 3)]


def test_weekday_label():
    assert weekday_label(date(2026, 6, 1)) == "周一"


def test_generate_balanced_month():
    team = [Person(name=n) for n in ("甲", "乙", "丙", "丁")]
    config = ScheduleConfig(
        team=team,
        start=date(2026, 6, 1),
        end=date(2026, 6, 30),
        rules=Rules(max_consecutive=2, max_per_person_per_month=10),
        seed=1,
    )
    result = generate_schedule(config)
    assert len(result.assignments) == 30
    assert set(result.counts.keys()) == {"甲", "乙", "丙", "丁"}
    assert max(result.counts.values()) - min(result.counts.values()) <= 2


def test_unavailable_person_skipped():
    team = [
        Person(name="甲"),
        Person(name="乙", unavailable={date(2026, 6, 1)}),
    ]
    config = ScheduleConfig(
        team=team,
        start=date(2026, 6, 1),
        end=date(2026, 6, 1),
        rules=Rules(max_consecutive=3),
        seed=0,
    )
    result = generate_schedule(config)
    assert result.assignments[0].person == "甲"


def test_impossible_schedule_raises():
    team = [Person(name="甲", unavailable={date(2026, 6, 1)})]
    config = ScheduleConfig(
        team=team,
        start=date(2026, 6, 1),
        end=date(2026, 6, 1),
        rules=Rules(),
        seed=0,
    )
    with pytest.raises(RuntimeError):
        generate_schedule(config)


def test_reproducible_with_seed():
  team = [Person(name=n) for n in ("A", "B", "C")]
  base = dict(
      team=team,
      start=date(2026, 7, 1),
      end=date(2026, 7, 14),
      rules=Rules(max_consecutive=2),
  )
  r1 = generate_schedule(ScheduleConfig(**base, seed=99))
  r2 = generate_schedule(ScheduleConfig(**base, seed=99))
  assert [a.person for a in r1.assignments] == [a.person for a in r2.assignments]
