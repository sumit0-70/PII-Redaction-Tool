"""
faker_utils.py

Generates realistic fake replacements for detected PII while ensuring
that the same original value is always replaced with the same fake value.
"""

from __future__ import annotations

import random
from faker import Faker

fake = Faker("en_IN")


class FakeDataGenerator:
    """
    Generates fake replacements for supported PII entities.
    """

    def __init__(self) -> None:
        self._cache: dict[tuple[str, str], str] = {}

    def get_fake_value(self, entity_type: str, original_value: str) -> str:
        """
        Returns a consistent fake value for the given entity.
        """

        key = (entity_type, original_value)

        if key in self._cache:
            return self._cache[key]

        fake_value = self._generate(entity_type)

        self._cache[key] = fake_value
        return fake_value

    def _generate(self, entity_type: str) -> str:
        entity_type = entity_type.upper()

        generators = {
            "PERSON": fake.name,
            "EMAIL_ADDRESS": fake.email,
            "PHONE_NUMBER": fake.phone_number,
            "ORGANIZATION": fake.company,
            "LOCATION": fake.address,
            "ADDRESS": fake.address,
            "IP_ADDRESS": fake.ipv4,
            "DATE_TIME": fake.date_of_birth,
            "CREDIT_CARD": fake.credit_card_number,
            "US_SSN": fake.ssn,
            "SSN": fake.ssn,
        }

        generator = generators.get(entity_type)

        if generator is None:
            return f"<REDACTED_{entity_type}>"

        value = generator()

        if callable(value):
            value = value()

        if not isinstance(value, str):
            value = str(value)

        value = value.replace("\n", ", ")

        return value

    def clear_cache(self) -> None:
        """
        Clears stored mappings.
        """
        self._cache.clear()

    def total_replacements(self) -> int:
        """
        Returns the number of unique replacements generated.
        """
        return len(self._cache)

    def replacement_mapping(self) -> dict[tuple[str, str], str]:
        """
        Returns all generated mappings.
        """
        return self._cache.copy()


fake_generator = FakeDataGenerator()