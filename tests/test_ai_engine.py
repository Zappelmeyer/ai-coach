from ai_coach.ai_engine import AIRecommendationEngine
from ai_coach.profile import AthleteProfile, Goal, Sex, TrainingExperience


def test_recommendation_engine_returns_reasonable_values():
    engine = AIRecommendationEngine()
    profile = AthleteProfile(
        name="Test",
        age=31,
        sex=Sex.MALE,
        height_cm=180,
        weight_kg=85,
        goal=Goal.BULK,
        training_days_per_week=5,
        experience=TrainingExperience.INTERMEDIATE,
        body_fat_percent=14.0,
    )
    insight = engine.recommend(profile)

    assert 10 <= insight.recommended_weekly_sets <= 28
    assert 5.5 <= insight.target_session_rpe <= 9.0
    assert 4 <= insight.deload_frequency_weeks <= 12
    assert 0.0 <= insight.confidence <= 1.0
