"""Nutrition planning utilities for the AI bodybuilding coach."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

from .profile import AthleteProfile, Goal


@dataclass(slots=True)
class Meal:
    """A single meal recommendation with macro breakdown."""

    name: str
    ingredients: List[str]
    calories: float
    protein_g: float
    carbs_g: float
    fats_g: float

    def scaled(self, factor: float) -> "Meal":
        return Meal(
            name=self.name,
            ingredients=self.ingredients,
            calories=self.calories * factor,
            protein_g=self.protein_g * factor,
            carbs_g=self.carbs_g * factor,
            fats_g=self.fats_g * factor,
        )


@dataclass(slots=True)
class DailyNutritionPlan:
    """Daily plan summarising meals and macro totals."""

    meals: List[Meal]
    total_calories: float
    total_protein_g: float
    total_carbs_g: float
    total_fats_g: float
    hydration_goal_l: float
    supplementation_notes: List[str]

    def describe(self) -> str:
        lines: List[str] = ["Daily Meal Plan:"]
        for meal in self.meals:
            lines.append(
                f"\n{meal.name} — {meal.calories:.0f} kcal | {meal.protein_g:.0f}P {meal.carbs_g:.0f}C {meal.fats_g:.0f}F"
            )
            lines.extend([f"  • {ingredient}" for ingredient in meal.ingredients])
        lines.append(
            f"\nTotals: {self.total_calories:.0f} kcal, {self.total_protein_g:.0f}g protein, {self.total_carbs_g:.0f}g carbs, {self.total_fats_g:.0f}g fats"
        )
        lines.append(f"Hydration Goal: {self.hydration_goal_l:.1f} L of water per day")
        if self.supplementation_notes:
            lines.append("Supplementation:")
            lines.extend([f"- {note}" for note in self.supplementation_notes])
        return "\n".join(lines)


_BASE_MEALS: List[Meal] = [
    Meal(
        "Anabolic Breakfast",
        ["6 egg whites", "1 whole egg", "80g oats with berries", "10g almond butter"],
        calories=510,
        protein_g=48,
        carbs_g=52,
        fats_g=14,
    ),
    Meal(
        "Lean Mass Lunch",
        ["150g grilled chicken", "150g jasmine rice", "100g broccoli", "10g olive oil"],
        calories=610,
        protein_g=52,
        carbs_g=68,
        fats_g=16,
    ),
    Meal(
        "Pre-Workout Fuel",
        ["1 scoop whey protein", "1 banana", "40g cream of rice"],
        calories=360,
        protein_g=32,
        carbs_g=52,
        fats_g=4,
    ),
    Meal(
        "Post-Workout Recovery",
        ["170g greek yoghurt", "40g honey", "30g granola", "20g walnuts"],
        calories=420,
        protein_g=32,
        carbs_g=45,
        fats_g=14,
    ),
    Meal(
        "Evening Feast",
        ["180g lean beef", "200g sweet potato", "120g asparagus"],
        calories=640,
        protein_g=55,
        carbs_g=56,
        fats_g=18,
    ),
]


class NutritionPlanGenerator:
    """Generate nutrition plans using macro targets from the athlete profile."""

    def __init__(self, meal_library: List[Meal] | None = None) -> None:
        self.meal_library = meal_library or _BASE_MEALS

    def build_plan(self, profile: AthleteProfile) -> DailyNutritionPlan:
        profile.validate()
        meals = self._select_meals(profile)
        total_calories = sum(meal.calories for meal in meals)
        factor = profile.calorie_target() / total_calories if total_calories else 1
        scaled_meals = [meal.scaled(factor) for meal in meals]
        totals = self._totals(scaled_meals)
        hydration_goal = max(profile.weight_kg * 0.04, 3.0)
        supplementation = self._supplementation_notes(profile)
        return DailyNutritionPlan(
            meals=scaled_meals,
            total_calories=totals["calories"],
            total_protein_g=totals["protein"],
            total_carbs_g=totals["carbs"],
            total_fats_g=totals["fats"],
            hydration_goal_l=hydration_goal,
            supplementation_notes=supplementation,
        )

    def _select_meals(self, profile: AthleteProfile) -> List[Meal]:
        # Basic meal periodization depending on goal
        if profile.goal == Goal.CUT:
            return [self.meal_library[0], self.meal_library[2], self.meal_library[3]]
        if profile.goal == Goal.RECOMP:
            return [self.meal_library[0], self.meal_library[2], self.meal_library[4]]
        return [self.meal_library[0], self.meal_library[1], self.meal_library[3], self.meal_library[4]]

    def _totals(self, meals: List[Meal]) -> dict[str, float]:
        calories = sum(meal.calories for meal in meals)
        protein = sum(meal.protein_g for meal in meals)
        carbs = sum(meal.carbs_g for meal in meals)
        fats = sum(meal.fats_g for meal in meals)
        return {"calories": calories, "protein": protein, "carbs": carbs, "fats": fats}

    def _supplementation_notes(self, profile: AthleteProfile) -> List[str]:
        notes = ["Creatine Monohydrate 5g daily"]
        if profile.goal == Goal.CUT:
            notes.append("Consider EAAs/BCAAs around fasted cardio")
        if profile.goal == Goal.BULK:
            notes.append("Omega-3 fish oil to support health at higher calorie intake")
        if profile.body_fat_percent and profile.body_fat_percent > 18:
            notes.append("Add fibre supplement to support satiety")
        if "vegan" in (pref.lower() for pref in profile.dietary_preferences):
            notes.append("Ensure adequate B12 and iron intake")
        return notes
