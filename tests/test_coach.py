from ai_coach.coach import Coach
from ai_coach.profile import AthleteProfile, Goal, Sex, TrainingExperience


def make_profile(days: int, goal: Goal = Goal.BULK) -> AthleteProfile:
    return AthleteProfile(
        name="Test",
        age=30,
        sex=Sex.MALE,
        height_cm=178,
        weight_kg=85,
        goal=goal,
        training_days_per_week=days,
        experience=TrainingExperience.INTERMEDIATE,
    )


def test_training_plan_days_match_frequency():
    coach = Coach()
    profile = make_profile(4)
    session = coach.run_session(profile)
    assert len(session.training_plan.weekly_days) == 4
    assert session.ai_insight.recommended_weekly_sets > 0


def test_nutrition_plan_matches_calories():
    coach = Coach()
    profile = make_profile(5, Goal.CUT)
    session = coach.run_session(profile)
    target = profile.calorie_target()
    assert abs(session.nutrition_plan.total_calories - target) / target < 0.05
    assert 0.0 <= session.ai_insight.confidence <= 1.0
