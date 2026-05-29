"""Command-line interface for duty scheduling."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from duty_scheduler.config_loader import load_config
from duty_scheduler.engine import generate_schedule
from duty_scheduler.export import write_schedule_csv, write_summary_csv


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="duty-scheduler",
        description="Generate fair duty/on-call schedules from a YAML config.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    gen = sub.add_parser("generate", help="Generate a schedule from config")
    gen.add_argument(
        "-c",
        "--config",
        type=Path,
        default=Path("config.yaml"),
        help="Path to YAML config (default: config.yaml)",
    )
    gen.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=Path("output"),
        help="Directory for CSV output (default: output)",
    )
    return parser


def cmd_generate(config_path: Path, output_dir: Path) -> int:
    """Run schedule generation and write CSV files."""
    if not config_path.is_file():
        print(f"Config not found: {config_path}", file=sys.stderr)
        return 1

    config = load_config(config_path)
    result = generate_schedule(config)

    schedule_path = output_dir / "schedule.csv"
    summary_path = output_dir / "summary.csv"
    write_schedule_csv(schedule_path, config, result)
    write_summary_csv(summary_path, config, result)

    print(f"Wrote {schedule_path}")
    print(f"Wrote {summary_path}")
    print("Summary:")
    for name in sorted(result.counts, key=result.counts.get, reverse=True):
        print(f"  {name}: {result.counts[name]} shifts")
    return 0


def main(argv: list[str] | None = None) -> int:
    """CLI entry point."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "generate":
        return cmd_generate(args.config, args.output_dir)
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
