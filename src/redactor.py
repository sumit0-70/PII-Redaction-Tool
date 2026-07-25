"""
redactor.py

Coordinates PII detection and anonymization for DOCX documents.
"""

from __future__ import annotations

from pathlib import Path

from docx import Document

from detector import PIIDetector, DetectedEntity
from docx_utils import DocxProcessor
from faker_utils import fake_generator


class PIIRedactor:
    """
    Redacts Personally Identifiable Information (PII)
    from Microsoft Word documents.
    """

    def __init__(self) -> None:
        self.detector = PIIDetector()

    def _replacement(self, entity: DetectedEntity) -> str:
        """
        Returns a consistent fake replacement for a detected entity.
        """

        return fake_generator.get_fake_value(
            entity.entity_type,
            entity.text,
        )

    def redact_document(
        self,
        input_path: str | Path,
        output_path: str | Path,
    ) -> None:
        """
        Redacts the input DOCX and writes the result.

        Args:
            input_path: Source DOCX.
            output_path: Destination DOCX.
        """

        document = Document(input_path)

        DocxProcessor.process_document(
            document=document,
            detector=self.detector,
            replacement_fn=self._replacement,
        )

        output_path = Path(output_path)
        output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        document.save(output_path)