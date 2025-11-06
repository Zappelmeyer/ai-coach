"""Command line interface for the AI bodybuilding coach."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import List

from .coach import Coach
from .profile import AthleteProfile, Goal, Sex, TrainingExperience


def parse_args(argv: List[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="AI Bodybuilding Coach")
    parser.add_argument("name", help="Name of the athlete")
    parser.add_argument("age", type=int, help="Age in years")
    parser.add_argument("sex", choices=[s.value for s in Sex], help="Sex (male/female)")
    parser.add_argument("height_cm", type=float, help="Height in centimeters")
    parser.add_argument("weight_kg", type=float, help="Weight in kilograms")
    parser.add_argument(
        "goal",
        choices=[g.value for g in Goal],
        help="Primary goal: bulk, cut or recomp",
    )
    parser.add_argument(
        "training_days_per_week",
        type=int,
        help="Number of training days per week (1-7)",
    )
    parser.add_argument(
        "--experience",
        choices=[e.value for e in TrainingExperience],
        default=TrainingExperience.BEGINNER.value,
        help="Resistance training experience level",
    )
    parser.add_argument(
        "--body-fat-percent",
        type=float,
        dest="body_fat_percent",
        help="Estimated body fat percentage",
    )
    parser.add_argument(
        "--dietary-preference",
        action="append",
        dest="dietary_preferences",
        default=[],
        help="Dietary preference or restriction (can be provided multiple times)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Optional path to save the coaching report to a text file",
    )
    return parser.parse_args(argv)


def run_cli(argv: List[str] | None = None) -> str:
    args = parse_args(argv)
    profile = AthleteProfile(
        name=args.name,
        age=args.age,
        sex=Sex(args.sex),
        height_cm=args.height_cm,
        weight_kg=args.weight_kg,
        goal=Goal(args.goal),
        training_days_per_week=args.training_days_per_week,
        experience=TrainingExperience(args.experience),
        body_fat_percent=args.body_fat_percent,
        dietary_preferences=list(args.dietary_preferences),
    )
    coach = Coach()
    session = coach.run_session(profile)
    report = session.describe()
    if args.output:
        args.output.write_text(report, encoding="utf-8")
    return report


def main() -> None:
    report = run_cli()
    print(report)


if __name__ == "__main__":
    main()
