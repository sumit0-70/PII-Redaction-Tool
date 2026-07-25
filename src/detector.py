"""
detector.py

Detects Personally Identifiable Information (PII) using
Microsoft Presidio and custom regular expressions.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List

from presidio_analyzer import AnalyzerEngine


@dataclass(slots=True)
class DetectedEntity:
    text: str
    entity_type: str
    start: int
    end: int
    score: float


class PIIDetector:

    def __init__(self) -> None:

        self.analyzer = AnalyzerEngine()

        self.supported_entities = [
            "PERSON",
            "EMAIL_ADDRESS",
            "PHONE_NUMBER",
            "ORGANIZATION",
            "LOCATION",
            "DATE_TIME",
            "IP_ADDRESS",
            "CREDIT_CARD",
            "US_SSN",
        ]

        self.patterns = {
            "EMAIL_ADDRESS": re.compile(
                r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
            ),

            "PHONE_NUMBER": re.compile(
                r"(?:\+91[\s\-]?)?[6-9]\d{9}\b"
            ),

            "IP_ADDRESS": re.compile(
                r"\b(?:\d{1,3}\.){3}\d{1,3}\b"
            ),

            "DATE_TIME": re.compile(
                r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b"
            ),

            "CREDIT_CARD": re.compile(
                r"\b(?:\d[ -]?){13,19}\b"
            ),

            "US_SSN": re.compile(
                r"\b\d{3}-\d{2}-\d{4}\b"
            ),
        }

        # Conservative fallback for Indian names.
        self.person_pattern = re.compile(
            r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,3})\b"
        )

        self.person_stopwords = {
            "Board Of Directors",
            "Offer For Sale",
            "Book Running Lead",
            "Lead Manager",
            "Registered Office",
            "Corporate Office",
            "Risk Factors",
            "Issue Price",
            "Face Value",
            "Company Limited",
            "Private Limited",
            "Limited Liability",
        }

    def detect(self, text: str) -> List[DetectedEntity]:

        entities: List[DetectedEntity] = []

        presidio_results = self.analyzer.analyze(
            text=text,
            language="en",
            entities=self.supported_entities,
        )

        for result in presidio_results:

            if result.score < 0.40:
                continue

            entities.append(
                DetectedEntity(
                    text=text[result.start:result.end],
                    entity_type=result.entity_type,
                    start=result.start,
                    end=result.end,
                    score=result.score,
                )
            )

        entities.extend(self._detect_regex(text))

        entities.extend(
            self._detect_person_fallback(
                text,
                entities,
            )
        )

        return self._merge_entities(entities)

    def _detect_regex(self, text: str) -> List[DetectedEntity]:

        entities = []

        for entity_type, pattern in self.patterns.items():

            for match in pattern.finditer(text):

                entities.append(
                    DetectedEntity(
                        text=match.group(),
                        entity_type=entity_type,
                        start=match.start(),
                        end=match.end(),
                        score=1.0,
                    )
                )

        return entities

    def _detect_person_fallback(
        self,
        text: str,
        existing: List[DetectedEntity],
    ) -> List[DetectedEntity]:

        entities = []

        for match in self.person_pattern.finditer(text):

            name = match.group(1).strip()

            if name in self.person_stopwords:
                continue

            if len(name.split()) < 2:
                continue

            overlap = any(
                not (
                    match.end(1) <= e.start
                    or match.start(1) >= e.end
                )
                for e in existing
            )

            if overlap:
                continue

            entities.append(
                DetectedEntity(
                    text=name,
                    entity_type="PERSON",
                    start=match.start(1),
                    end=match.end(1),
                    score=0.45,
                )
            )

        return entities

    @staticmethod
    def _merge_entities(
        entities: List[DetectedEntity],
    ) -> List[DetectedEntity]:

        if not entities:
            return []

        entities.sort(
            key=lambda e: (
                e.start,
                -e.score,
                -(e.end - e.start),
            )
        )

        merged: List[DetectedEntity] = []

        for entity in entities:

            overlap_index = None

            for idx, existing in enumerate(merged):

                if (
                    entity.start < existing.end
                    and entity.end > existing.start
                ):
                    overlap_index = idx
                    break

            if overlap_index is None:
                merged.append(entity)
                continue

            existing = merged[overlap_index]

            if (
                entity.score > existing.score
                or (
                    entity.score == existing.score
                    and (entity.end - entity.start)
                    > (existing.end - existing.start)
                )
            ):
                merged[overlap_index] = entity

        return sorted(
            merged,
            key=lambda e: e.start,
        )