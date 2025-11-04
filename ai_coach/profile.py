"""Domain models for athlete profiles and related calculations."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Iterable, List


class Sex(str, Enum):
    """Sex enumeration used for metabolic calculations."""

    MALE = "male"
    FEMALE = "female"


class Goal(str, Enum):
    """Training goal enumeration."""

    BULK = "bulk"
    CUT = "cut"
    RECOMP = "recomp"


class TrainingExperience(str, Enum):
    """Experience level enumeration."""

    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


@dataclass(slots=True)
class AthleteProfile:
    """Represents an athlete the coach can generate plans for."""

    name: str
    age: int
    sex: Sex
    height_cm: float
    weight_kg: float
    goal: Goal
    training_days_per_week: int
    experience: TrainingExperience = TrainingExperience.BEGINNER
    body_fat_percent: float | None = None
    dietary_preferences: List[str] = field(default_factory=list)

    def activity_factor(self) -> float:
        """Estimate activity factor based on training days."""

        days = self.training_days_per_week
        if days <= 2:
            return 1.35
        if days <= 3:
            return 1.45
        if days <= 4:
            return 1.55
        if days <= 5:
            return 1.65
        return 1.75

    def bmr(self) -> float:
        """Basal Metabolic Rate using the Mifflin-St Jeor equation."""

        base = 10 * self.weight_kg + 6.25 * self.height_cm - 5 * self.age
        if self.sex == Sex.MALE:
            base += 5
        else:
            base -= 161
        return base

    def tdee(self) -> float:
        """Total daily energy expenditure."""

        return self.bmr() * self.activity_factor()

    def calorie_target(self) -> float:
        """Adjust calories based on goal."""

        tdee = self.tdee()
        if self.goal == Goal.BULK:
            return tdee + 250
        if self.goal == Goal.CUT:
            return tdee - 500
        return tdee

    def protein_target(self) -> float:
        """Protein target in grams based on goal and experience."""

        base = 2.0
        if self.goal == Goal.BULK:
            base = 2.2
        elif self.goal == Goal.CUT:
            base = 2.4
        elif self.experience == TrainingExperience.BEGINNER:
            base = 1.8
        return base * self.weight_kg

    def fat_target(self) -> float:
        """Fat target in grams based on total calories."""

        calories = self.calorie_target()
        # keep fats within 25-30% of total calories
        fat_calories = calories * 0.27
        return fat_calories / 9

    def carbohydrate_target(self) -> float:
        """Carbohydrate target in grams after protein and fat are accounted for."""

        calories = self.calorie_target()
        protein_calories = self.protein_target() * 4
        fat_calories = self.fat_target() * 9
        remaining = max(calories - (protein_calories + fat_calories), 0)
        return remaining / 4

    def validate(self) -> None:
        """Validate that the profile has sensible values."""

        if self.age < 16:
            raise ValueError("The athlete must be at least 16 years old.")
        if not 120 <= self.height_cm <= 220:
            raise ValueError("Height must be between 120cm and 220cm.")
        if not 40 <= self.weight_kg <= 200:
            raise ValueError("Weight must be between 40kg and 200kg.")
        if not 1 <= self.training_days_per_week <= 7:
            raise ValueError("Training days must be between 1 and 7 per week.")

    def describe_preferences(self) -> str:
        """Return a human readable description of dietary preferences."""

        if not self.dietary_preferences:
            return "No restrictions"
        return ", ".join(self.dietary_preferences)

    @classmethod
    def from_dict(cls, payload: dict[str, str | int | float | Iterable[str]]) -> "AthleteProfile":
        """Create a profile from a dictionary such as parsed CLI arguments."""

        preferences: Iterable[str] | None = payload.get("dietary_preferences")  # type: ignore[arg-type]
        preference_list = list(preferences or [])
        return cls(
            name=str(payload["name"]),
            age=int(payload["age"]),
            sex=Sex(str(payload["sex"]).lower()),
            height_cm=float(payload["height_cm"]),
            weight_kg=float(payload["weight_kg"]),
            goal=Goal(str(payload["goal"]).lower()),
            training_days_per_week=int(payload["training_days_per_week"]),
            experience=TrainingExperience(str(payload.get("experience", TrainingExperience.BEGINNER)).lower()),
            body_fat_percent=float(payload["body_fat_percent"]) if payload.get("body_fat_percent") is not None else None,
            dietary_preferences=preference_list,
        )
