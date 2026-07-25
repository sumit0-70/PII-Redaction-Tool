"""
main.py

Entry point for the Enterprise Data Assignment.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from time import perf_counter

from redactor import PIIRedactor
from faker_utils import fake_generator


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Redact Personally Identifiable Information from a DOCX file."
    )

    parser.add_argument(
        "--input",
        required=True,
        help="Input DOCX file",
    )

    parser.add_argument(
        "--output",
        required=True,
        help="Output DOCX file",
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    input_path = Path(args.input)

    if not input_path.exists():
        raise FileNotFoundError(
            f"Input file not found: {input_path}"
        )

    output_path = Path(args.output)

    redactor = PIIRedactor()

    start = perf_counter()

    redactor.redact_document(
        input_path=input_path,
        output_path=output_path,
    )

    elapsed = perf_counter() - start

    print("\n========== Redaction Summary ==========")
    print(f"Input File        : {input_path}")
    print(f"Output File       : {output_path}")
    print(f"Execution Time    : {elapsed:.2f} seconds")
    print(
        f"Unique Replacements: {fake_generator.total_replacements()}"
    )
    print("=======================================\n")


if __name__ == "__main__":
    main()