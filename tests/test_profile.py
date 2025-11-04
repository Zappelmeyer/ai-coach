import pytest

from ai_coach.profile import AthleteProfile, Goal, Sex, TrainingExperience


def test_calorie_target_bulk_increases_tdee():
    profile = AthleteProfile(
        name="Alex",
        age=28,
        sex=Sex.MALE,
        height_cm=180,
        weight_kg=82,
        goal=Goal.BULK,
        training_days_per_week=5,
        experience=TrainingExperience.INTERMEDIATE,
    )
    tdee = profile.tdee()
    target = profile.calorie_target()
    assert target > tdee
    assert target - tdee == pytest.approx(250, rel=0.05)
