"""Training plan generation logic for the AI coach."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

from .profile import AthleteProfile, Goal, TrainingExperience


@dataclass(slots=True)
class Exercise:
    """Represents a single exercise recommendation."""

    name: str
    muscle_group: str
    rep_scheme: str
    notes: str = ""


@dataclass(slots=True)
class WorkoutDay:
    """A themed workout day with a list of exercises."""

    focus: str
    exercises: List[Exercise]

    def describe(self) -> str:
        blocks = [f"- {exercise.name} ({exercise.muscle_group}) — {exercise.rep_scheme}" for exercise in self.exercises]
        if any(exercise.notes for exercise in self.exercises):
            blocks.extend(
                [f"    note: {exercise.notes}" for exercise in self.exercises if exercise.notes]
            )
        return "\n".join(blocks)


@dataclass(slots=True)
class TrainingPlan:
    """A weekly training plan."""

    name: str
    weekly_days: List[WorkoutDay]
    focus_points: List[str]

    def describe(self) -> str:
        lines: List[str] = [f"Training split: {self.name}"]
        for idx, day in enumerate(self.weekly_days, start=1):
            lines.append(f"\nDay {idx}: {day.focus}")
            lines.append(day.describe())
        if self.focus_points:
            lines.append("\nFocus Points:")
            lines.extend([f"- {point}" for point in self.focus_points])
        return "\n".join(lines)


_BASE_LIBRARY: dict[str, List[Exercise]] = {
    "push": [
        Exercise("Barbell Bench Press", "Chest", "4 x 6-8", "Control the eccentric phase"),
        Exercise("Incline Dumbbell Press", "Chest", "3 x 8-10"),
        Exercise("Seated Dumbbell Shoulder Press", "Shoulders", "3 x 8-10"),
        Exercise("Cable Fly", "Chest", "3 x 12-15", "Finish with deep stretch"),
        Exercise("Overhead Cable Extension", "Triceps", "3 x 10-12"),
        Exercise("Dips", "Chest/Triceps", "3 x AMRAP", "Keep torso slightly forward"),
    ],
    "pull": [
        Exercise("Weighted Pull-ups", "Back", "4 x 6-8", "Use full range of motion"),
        Exercise("Barbell Row", "Back", "3 x 6-8"),
        Exercise("Lat Pulldown", "Lats", "3 x 10-12"),
        Exercise("Chest Supported Row", "Upper Back", "3 x 10-12"),
        Exercise("Face Pull", "Rear Delts", "3 x 15-20"),
        Exercise("Hammer Curl", "Biceps", "3 x 10-12"),
    ],
    "legs": [
        Exercise("Back Squat", "Quads/Glutes", "4 x 5-8", "Brace your core"),
        Exercise("Romanian Deadlift", "Hamstrings", "3 x 6-8"),
        Exercise("Leg Press", "Quads", "3 x 10-12"),
        Exercise("Walking Lunge", "Glutes", "3 x 12-14 steps per leg"),
        Exercise("Leg Curl", "Hamstrings", "3 x 12-15"),
        Exercise("Standing Calf Raise", "Calves", "4 x 12-15"),
    ],
    "upper": [
        Exercise("Incline Bench Press", "Chest", "4 x 6-8"),
        Exercise("Pendlay Row", "Back", "4 x 6-8"),
        Exercise("Arnold Press", "Shoulders", "3 x 8-10"),
        Exercise("Cable Row", "Back", "3 x 10-12"),
        Exercise("Lat Raise", "Shoulders", "3 x 15-20"),
        Exercise("EZ Bar Curl", "Biceps", "3 x 10-12"),
        Exercise("Cable Triceps Pushdown", "Triceps", "3 x 10-12"),
    ],
    "lower": [
        Exercise("Front Squat", "Quads", "4 x 5-7"),
        Exercise("Deadlift", "Full Body", "3 x 3-5", "Leave 1-2 reps in reserve"),
        Exercise("Bulgarian Split Squat", "Quads/Glutes", "3 x 8-10"),
        Exercise("Leg Curl", "Hamstrings", "3 x 12-15"),
        Exercise("Seated Calf Raise", "Calves", "4 x 12-15"),
    ],
    "full_body": [
        Exercise("Trap Bar Deadlift", "Full Body", "4 x 4-6"),
        Exercise("Incline Dumbbell Press", "Chest", "3 x 8-10"),
        Exercise("Pull-up", "Back", "3 x 8-10"),
        Exercise("Goblet Squat", "Quads", "3 x 12-15"),
        Exercise("Hip Thrust", "Glutes", "3 x 10-12"),
        Exercise("Plank", "Core", "3 x 60s"),
    ],
}


class WorkoutPlanGenerator:
    """Generate workout plans from the base exercise library."""

    def __init__(self, exercise_library: dict[str, List[Exercise]] | None = None) -> None:
        self.library = exercise_library or _BASE_LIBRARY

    def build_plan(self, profile: AthleteProfile) -> TrainingPlan:
        profile.validate()
        days = profile.training_days_per_week
        if days <= 3:
            plan_days = self._full_body_or_upper_lower(profile)
        elif days == 4:
            plan_days = self._upper_lower_split()
        elif days == 5:
            plan_days = self._push_pull_legs(profile, include_upper_lower=True)
        else:
            plan_days = self._push_pull_legs(profile)
        focus_points = self._focus_points(profile)
        return TrainingPlan(name=self._plan_name(days), weekly_days=plan_days, focus_points=focus_points)

    def _plan_name(self, days: int) -> str:
        if days <= 3:
            return "Full Body Hybrid"
        if days == 4:
            return "Upper/Lower Strength Hypertrophy"
        if days == 5:
            return "Push/Pull/Legs Hybrid"
        return "Push/Pull/Legs Intensified"

    def _focus_points(self, profile: AthleteProfile) -> List[str]:
        cues = [
            "Prioritise progressive overload with 1-2% weekly load increases",
            "Track your workouts to ensure consistent progression",
            "Sleep 7-9 hours to aid recovery",
        ]
        if profile.goal == Goal.BULK:
            cues.append("Keep reps in reserve between 1-3 for compound lifts")
        if profile.goal == Goal.CUT:
            cues.append("Add 10-15 minutes of steady-state cardio on rest days")
        if profile.experience == TrainingExperience.BEGINNER:
            cues.append("Focus on technique: film your main lifts once per week")
        else:
            cues.append("Incorporate periodisation: undulate volume across weeks")
        return cues

    def _full_body_or_upper_lower(self, profile: AthleteProfile) -> List[WorkoutDay]:
        if profile.training_days_per_week == 3:
            return [
                WorkoutDay("Full Body A", self.library["full_body"]),
                WorkoutDay("Full Body B", self.library["full_body"][:]),
                WorkoutDay("Full Body C", self.library["full_body"][:]),
            ]
        return [
            WorkoutDay("Upper Body", self.library["upper"]),
            WorkoutDay("Lower Body", self.library["lower"]),
        ]

    def _upper_lower_split(self) -> List[WorkoutDay]:
        return [
            WorkoutDay("Upper Strength", self.library["upper"]),
            WorkoutDay("Lower Strength", self.library["lower"]),
            WorkoutDay("Upper Hypertrophy", self.library["upper"][:]),
            WorkoutDay("Lower Hypertrophy", self.library["lower"][:]),
        ]

    def _push_pull_legs(self, profile: AthleteProfile, include_upper_lower: bool = False) -> List[WorkoutDay]:
        days: List[WorkoutDay] = [
            WorkoutDay("Push", self.library["push"]),
            WorkoutDay("Pull", self.library["pull"]),
            WorkoutDay("Legs", self.library["legs"]),
        ]
        if include_upper_lower:
            days.append(WorkoutDay("Upper Accessory", self.library["upper"][:]))
            days.append(WorkoutDay("Lower Accessory", self.library["lower"][:]))
        else:
            days.extend(
                [
                    WorkoutDay("Push Volume", self.library["push"][:]),
                    WorkoutDay("Pull Volume", self.library["pull"][:]),
                ]
            )
        if profile.experience == TrainingExperience.ADVANCED:
            days.append(
                WorkoutDay(
                    "Weak Point Specialisation",
                    [
                        Exercise("Incline Cable Fly", "Chest", "4 x 12-15"),
                        Exercise("Single Arm Row", "Lats", "4 x 10-12"),
                        Exercise("Leg Extension", "Quads", "4 x 15-20"),
                        Exercise("Nordic Curl", "Hamstrings", "3 x 5-8"),
                    ],
                )
            )
        return days
