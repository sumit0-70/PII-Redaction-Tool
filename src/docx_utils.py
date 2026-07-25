"""
docx_utils.py

Utilities for processing Microsoft Word (.docx) documents while
preserving formatting during PII replacement.
"""

from __future__ import annotations

from typing import Callable

from docx.document import Document
from docx.text.paragraph import Paragraph
from docx.table import Table

from detector import DetectedEntity


ReplacementCallback = Callable[[DetectedEntity], str]


class DocxProcessor:
    """
    Handles run-aware replacement in DOCX files.
    """

    @staticmethod
    def replace_in_paragraph(
        paragraph: Paragraph,
        entities: list[DetectedEntity],
        replacement_fn: ReplacementCallback,
    ) -> None:
        """
        Replace entities inside a paragraph while preserving run formatting.
        """

        if not entities:
            return

        # Build full paragraph text
        full_text = "".join(run.text for run in paragraph.runs)

        if not full_text:
            return

        # Map every character to its run
        char_map: list[tuple[int, int]] = []

        for run_index, run in enumerate(paragraph.runs):
            for char_index in range(len(run.text)):
                char_map.append((run_index, char_index))

        # Replace from end to beginning
        entities = sorted(
            entities,
            key=lambda entity: entity.start,
            reverse=True,
        )

        for entity in entities:

            replacement = replacement_fn(entity)

            start = entity.start
            end = entity.end

            if start >= len(char_map):
                continue

            if end - 1 >= len(char_map):
                continue

            start_run, start_offset = char_map[start]
            end_run, end_offset = char_map[end - 1]

            # Entire entity inside one run
            if start_run == end_run:

                run = paragraph.runs[start_run]

                run.text = (
                    run.text[:start_offset]
                    + replacement
                    + run.text[end_offset + 1 :]
                )

                continue

            # Entity spans multiple runs

            first_run = paragraph.runs[start_run]

            first_run.text = (
                first_run.text[:start_offset]
                + replacement
            )

            # Empty middle runs
            for run_idx in range(start_run + 1, end_run):
                paragraph.runs[run_idx].text = ""

            last_run = paragraph.runs[end_run]

            last_run.text = last_run.text[end_offset + 1 :]

    @classmethod
    def process_document(
        cls,
        document: Document,
        detector,
        replacement_fn: ReplacementCallback,
    ) -> None:
        """
        Process the complete document.
        """

        # Body paragraphs
        for paragraph in document.paragraphs:

            entities = detector.detect(paragraph.text)

            cls.replace_in_paragraph(
                paragraph,
                entities,
                replacement_fn,
            )

        # Tables
        for table in document.tables:
            cls._process_table(
                table,
                detector,
                replacement_fn,
            )

        # Headers & Footers
        for section in document.sections:

            cls._process_container(
                section.header,
                detector,
                replacement_fn,
            )

            cls._process_container(
                section.footer,
                detector,
                replacement_fn,
            )

    @classmethod
    def _process_table(
        cls,
        table: Table,
        detector,
        replacement_fn: ReplacementCallback,
    ) -> None:

        for row in table.rows:
            for cell in row.cells:

                cls._process_container(
                    cell,
                    detector,
                    replacement_fn,
                )

    @classmethod
    def _process_container(
        cls,
        container,
        detector,
        replacement_fn: ReplacementCallback,
    ) -> None:

        for paragraph in container.paragraphs:

            entities = detector.detect(paragraph.text)

            cls.replace_in_paragraph(
                paragraph,
                entities,
                replacement_fn,
            )

        for table in getattr(container, "tables", []):

            cls._process_table(
                table,
                detector,
                replacement_fn,
            )