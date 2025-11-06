"""High level coordination for the AI bodybuilding coach."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

from .ai_engine import AIRecommendationEngine, AITrainingInsight
from .nutrition import DailyNutritionPlan, NutritionPlanGenerator
from .profile import AthleteProfile
from .training import TrainingPlan, WorkoutPlanGenerator


@dataclass(slots=True)
class CoachingSession:
    """Full output for a coaching session."""

    profile: AthleteProfile
    training_plan: TrainingPlan
    nutrition_plan: DailyNutritionPlan
    ai_insight: AITrainingInsight
    weekly_focus: List[str]
    recovery_protocol: List[str]

    def describe(self) -> str:
        lines: List[str] = [f"Athlete: {self.profile.name}"]
        lines.append(f"Goal: {self.profile.goal.value.title()} | Experience: {self.profile.experience.value.title()}")
        lines.append(f"Calories Target: {self.profile.calorie_target():.0f} kcal")
        lines.append(f"Macros: {self.profile.protein_target():.0f}P/{self.profile.carbohydrate_target():.0f}C/{self.profile.fat_target():.0f}F")
        lines.append("\n" + self.training_plan.describe())
        lines.append("\n" + self.nutrition_plan.describe())
        if self.ai_insight:
            lines.append("\nAI Training Insights:")
            lines.extend([f"- {item}" for item in self.ai_insight.describe()])
        if self.weekly_focus:
            lines.append("\nWeekly Focus:")
            lines.extend([f"- {focus}" for focus in self.weekly_focus])
        if self.recovery_protocol:
            lines.append("\nRecovery Protocol:")
            lines.extend([f"- {note}" for note in self.recovery_protocol])
        return "\n".join(lines)


class Coach:
    """Main entrypoint to run a coaching session."""

    def __init__(self) -> None:
        self.training_generator = WorkoutPlanGenerator()
        self.nutrition_generator = NutritionPlanGenerator()
        self.ai_engine = AIRecommendationEngine()

    def run_session(self, profile: AthleteProfile) -> CoachingSession:
        profile.validate()
        training_plan = self.training_generator.build_plan(profile)
        nutrition_plan = self.nutrition_generator.build_plan(profile)
        ai_insight = self.ai_engine.recommend(profile)
        weekly_focus = self._build_weekly_focus(profile)
        recovery = self._build_recovery_protocol(profile)
        return CoachingSession(
            profile=profile,
            training_plan=training_plan,
            nutrition_plan=nutrition_plan,
            ai_insight=ai_insight,
            weekly_focus=weekly_focus,
            recovery_protocol=recovery,
        )

    def _build_weekly_focus(self, profile: AthleteProfile) -> List[str]:
        focus = [
            "Log every workout and rate perceived exertion",
            "Perform mobility drills 10 minutes before lower body days",
        ]
        if profile.goal.value == "bulk":
            focus.append("Increase calories by ~100 if weight has not changed after 2 weeks")
        elif profile.goal.value == "cut":
            focus.append("Maintain at least 8,000 steps per day for additional energy expenditure")
        else:
            focus.append("Alternate between maintenance and slight deficit days to refine body composition")
        focus.append("Weekly check-in: bodyweight, measurements, progress photos")
        return focus

    def _build_recovery_protocol(self, profile: AthleteProfile) -> List[str]:
        notes = [
            "Sleep hygiene: consistent bedtime, limit screens 1h before",
            "Post-workout: stretch prime movers for 8-10 minutes",
            "Include 1 active recovery session (light cycling or swimming) weekly",
        ]
        if profile.training_days_per_week >= 5:
            notes.append("Schedule a deload every 6th week reducing volume by 30%")
        if profile.experience.value == "advanced":
            notes.append("Consider HRV tracking to manage fatigue")
        if profile.body_fat_percent and profile.body_fat_percent < 12:
            notes.append("Monitor libido and mood markers during aggressive dieting")
        return notes
