"""
scripts/evaluate.py

Run PII detection on a DOCX and optionally evaluate against ground-truth.

Usage:
  python scripts/evaluate.py --input input/Red Herring Prospectus.docx
  python scripts/evaluate.py --input input/Red Herring Prospectus.docx --ground-truth input/ground_truth.json

Ground-truth format (JSON):
  [ {"start": 12, "end": 20, "entity_type": "PERSON"}, ... ]

The script writes predictions to `output/predictions.json`.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable

from docx import Document

from src.detector import PIIDetector, DetectedEntity
from src.metrics import MetricsEvaluator, EntityLabel


def load_ground_truth(path: Path) -> list[EntityLabel]:
    if not path.exists():
        return []

    if path.suffix.lower() == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
    else:
        raise RuntimeError("Unsupported ground-truth format: use JSON")

    labels = [EntityLabel(**item) for item in data]
    return labels


def extract_full_text(document: Document) -> str:
    parts: list[str] = []

    # Body paragraphs
    for paragraph in document.paragraphs:
        parts.append(paragraph.text)

    # Tables (cell paragraphs)
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    parts.append(paragraph.text)

    # Headers & footers
    for section in document.sections:
        for paragraph in section.header.paragraphs:
            parts.append(paragraph.text)
        for paragraph in section.footer.paragraphs:
            parts.append(paragraph.text)

    return "\n".join(parts)


def run_detector_on_text(text: str, detector: PIIDetector) -> list[DetectedEntity]:
    return detector.detect(text)


def save_predictions(predictions: Iterable[DetectedEntity], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    data = []
    for p in predictions:
        data.append({
            "text": p.text,
            "entity_type": p.entity_type,
            "start": p.start,
            "end": p.end,
            "score": p.score,
        })

    out_path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run detection and optional evaluation")
    parser.add_argument("--input", required=True, help="Input DOCX file")
    parser.add_argument("--ground-truth", required=False, help="Optional ground-truth JSON file")
    parser.add_argument("--out", required=False, default="output/predictions.json", help="Predictions output path")

    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    document = Document(input_path)

    full_text = extract_full_text(document)

    detector = PIIDetector()

    # The detector is designed to work on chunks of text (paragraphs). Running
    # it on the concatenated full_text is a reasonable approach for evaluation
    # as long as the ground-truth uses the same character offsets.
    predictions = run_detector_on_text(full_text, detector)

    out_path = Path(args.out)
    save_predictions(predictions, out_path)

    print(f"Wrote {len(predictions)} predictions to: {out_path}")

    if args.ground_truth:
        gt_path = Path(args.ground_truth)
        gt = load_ground_truth(gt_path)

        if not gt:
            print("No ground-truth labels loaded; skipping evaluation.")
            return

        # Convert predictions to DetectedEntity objects compatible with metrics
        # (they already are). Call evaluator.
        results = MetricsEvaluator.evaluate(gt, predictions)

        print("Evaluation results:")
        print(json.dumps(results, indent=2))

        # Optionally update evaluation_report.md with results
        report_path = Path("evaluation_report.md")
        if report_path.exists():
            content = report_path.read_text(encoding="utf-8")
            insert = (
                "\n**Concrete Evaluation Results**\n\n"
                f"- **Accuracy**: {results.get('accuracy')}\n"
                f"- **Precision**: {results.get('precision')}\n"
                f"- **Recall**: {results.get('recall')}\n"
                f"- **F1 Score**: {results.get('f1_score')}\n"
            )

            if "**Concrete Evaluation Results**" in content:
                print("Report already contains concrete results; not overwriting.")
            else:
                content += "\n---\n" + insert
                report_path.write_text(content, encoding="utf-8")
                print(f"Appended concrete results to {report_path}")


if __name__ == "__main__":
    main()
