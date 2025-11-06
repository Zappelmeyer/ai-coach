"""Machine learning inspired training insights without external dependencies."""

from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property
from math import sqrt
from typing import Dict, Iterable, List, Sequence, Tuple

from .profile import AthleteProfile

_GOAL_ENCODING: Dict[str, float] = {"bulk": 0.0, "recomp": 0.5, "cut": 1.0}
_EXPERIENCE_ENCODING: Dict[str, float] = {"beginner": 0.0, "intermediate": 0.5, "advanced": 1.0}


@dataclass(slots=True)
class _DataPoint:
    features: Tuple[float, float, float, float, float]
    targets: Tuple[float, float, float]


@dataclass(slots=True)
class AITrainingInsight:
    """Prediction output from the ML recommendation engine."""

    recommended_weekly_sets: int
    target_session_rpe: float
    deload_frequency_weeks: int
    confidence: float

    def describe(self) -> List[str]:
        """Return human readable bullet points."""

        confidence_pct = int(round(self.confidence * 100))
        return [
            f"Empfohlene wöchentliche Satzanzahl: {self.recommended_weekly_sets} Sätze pro Hauptmuskelgruppe",
            f"Anvisierte durchschnittliche Trainingsintensität (RPE): {self.target_session_rpe:.1f}",
            f"Deload-Empfehlung: alle {self.deload_frequency_weeks} Wochen eine Entlastungswoche einplanen",
            f"Modellvertrauen: {confidence_pct}% basierend auf ähnlichen Athletenprofilen",
        ]


class AIRecommendationEngine:
    """Lightweight k-nearest-neighbour engine trained on synthetic coaching data."""

    def __init__(self, neighbours: int = 7) -> None:
        self._dataset: List[_DataPoint] = self._build_dataset()
        self._neighbours = neighbours

    def recommend(self, profile: AthleteProfile) -> AITrainingInsight:
        """Generate training insights for the supplied athlete."""

        features = self._encode_features(
            profile.goal.value,
            profile.experience.value,
            profile.training_days_per_week,
            profile.age,
            profile.body_fat_percent if profile.body_fat_percent is not None else 18.0,
        )
        ranked = sorted(self._dataset, key=lambda row: self._distance(row.features, features))
        neighbours = ranked[: self._neighbours]
        weights = self._weights(features, neighbours)
        weekly_sets = self._weighted_average(tuple(dp.targets[0] for dp in neighbours), weights)
        session_rpe = self._weighted_average(tuple(dp.targets[1] for dp in neighbours), weights)
        deload_weeks = self._weighted_average(tuple(dp.targets[2] for dp in neighbours), weights)
        confidence = self._confidence(features, neighbours)
        return AITrainingInsight(
            recommended_weekly_sets=int(round(weekly_sets)),
            target_session_rpe=self._clamp(session_rpe, 5.5, 9.0),
            deload_frequency_weeks=max(int(round(deload_weeks)), 4),
            confidence=confidence,
        )

    def _weights(self, features: Sequence[float], neighbours: Sequence[_DataPoint]) -> Tuple[float, ...]:
        weights: List[float] = []
        for row in neighbours:
            distance = self._distance(row.features, features)
            weights.append(1.0 / (distance + 1e-6))
        total = sum(weights)
        return tuple(weight / total for weight in weights)

    def _weighted_average(self, values: Sequence[float], weights: Sequence[float]) -> float:
        return sum(value * weight for value, weight in zip(values, weights))

    def _confidence(self, features: Sequence[float], neighbours: Sequence[_DataPoint]) -> float:
        avg_distance = sum(self._distance(row.features, features) for row in neighbours) / max(len(neighbours), 1)
        return self._clamp(1.0 / (1.0 + avg_distance), 0.0, 1.0)

    @staticmethod
    def _distance(a: Sequence[float], b: Sequence[float]) -> float:
        return sqrt(sum((ax - bx) ** 2 for ax, bx in zip(a, b)))

    @staticmethod
    def _encode_features(goal: str, experience: str, training_days: int, age: int, body_fat: float) -> Tuple[float, float, float, float, float]:
        return (
            _GOAL_ENCODING[goal],
            _EXPERIENCE_ENCODING[experience],
            training_days / 7.0,
            age / 60.0,
            body_fat / 40.0,
        )

    def _build_dataset(self) -> List[_DataPoint]:
        goals = ("bulk", "cut", "recomp")
        experiences = ("beginner", "intermediate", "advanced")
        training_days = (3, 4, 5, 6)
        ages = (22, 30, 38, 46)
        body_fats = (10.0, 16.0, 22.0, 28.0)

        dataset: List[_DataPoint] = []
        for goal in goals:
            goal_base_sets = {"bulk": 14.0, "cut": 11.0, "recomp": 12.0}[goal]
            goal_rpe_bias = {"bulk": 0.3, "cut": -0.2, "recomp": 0.0}[goal]
            goal_deload_bias = {"bulk": -1.0, "cut": 0.5, "recomp": 0.0}[goal]
            for exp in experiences:
                exp_set_adjust = {"beginner": -2.5, "intermediate": 0.0, "advanced": 3.0}[exp]
                exp_rpe_bias = {"beginner": -0.5, "intermediate": 0.0, "advanced": 0.4}[exp]
                exp_deload_bias = {"beginner": 2.0, "intermediate": 0.0, "advanced": -2.5}[exp]
                for days in training_days:
                    day_adjust = (days - 4) * 1.6
                    rpe_adjust = (days - 4) * 0.15
                    deload_adjust = -0.4 * (days - 4)
                    for age in ages:
                        age_adjust = (age - 32) * -0.08
                        age_rpe_adjust = (age - 32) * -0.02
                        age_deload_adjust = (age - 32) * 0.05
                        for body_fat in body_fats:
                            bf_adjust = (15.0 - body_fat) * 0.07
                            bf_rpe_adjust = (18.0 - body_fat) * 0.03
                            bf_deload_adjust = (body_fat - 20.0) * 0.03

                            weekly_sets = self._clamp(
                                goal_base_sets + exp_set_adjust + day_adjust + age_adjust + bf_adjust,
                                8,
                                28,
                            )
                            session_rpe = self._clamp(
                                7.0 + goal_rpe_bias + exp_rpe_bias + rpe_adjust + age_rpe_adjust + bf_rpe_adjust,
                                5.5,
                                9.0,
                            )
                            deload_weeks = self._clamp(
                                8.5 + goal_deload_bias + exp_deload_bias + deload_adjust + age_deload_adjust + bf_deload_adjust,
                                4.0,
                                12.0,
                            )

                            dataset.append(
                                _DataPoint(
                                    features=self._encode_features(goal, exp, days, age, body_fat),
                                    targets=(weekly_sets, session_rpe, deload_weeks),
                                )
                            )
        return dataset

    @staticmethod
    def _clamp(value: float, lower: float, upper: float) -> float:
        return max(lower, min(upper, value))

    @cached_property
    def feature_names(self) -> Iterable[str]:
        """Expose feature names for debugging and visualisation."""

        return ("goal", "experience", "training_days", "age", "body_fat")


__all__ = ["AIRecommendationEngine", "AITrainingInsight"]
