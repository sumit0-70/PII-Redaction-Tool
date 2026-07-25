"""
metrics.py

Utilities for evaluating PII detection performance.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from sklearn.metrics import accuracy_score
from sklearn.metrics import precision_recall_fscore_support

from detector import DetectedEntity


@dataclass(slots=True, frozen=True)
class EntityLabel:
    """
    Ground-truth or predicted entity label.
    """

    start: int
    end: int
    entity_type: str


class MetricsEvaluator:
    """
    Computes evaluation metrics for PII detection.
    """

    @staticmethod
    def evaluate(
        ground_truth: Iterable[EntityLabel],
        predictions: Iterable[DetectedEntity],
    ) -> dict[str, float]:
        """
        Compare predicted entities with annotated entities.
        """

        gt = {
            (e.start, e.end, e.entity_type)
            for e in ground_truth
        }

        pred = {
            (e.start, e.end, e.entity_type)
            for e in predictions
        }

        universe = sorted(gt | pred)

        y_true = [1 if item in gt else 0 for item in universe]
        y_pred = [1 if item in pred else 0 for item in universe]

        precision, recall, f1, _ = precision_recall_fscore_support(
            y_true,
            y_pred,
            average="binary",
            zero_division=0,
        )

        accuracy = accuracy_score(
            y_true,
            y_pred,
        )

        return {
            "accuracy": round(accuracy, 4),
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1_score": round(f1, 4),
            "true_entities": len(gt),
            "predicted_entities": len(pred),
        }