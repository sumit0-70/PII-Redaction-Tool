# Evaluation Report

## Enterprise Data Assignment – PII Detection and Redaction

---

## Objective

The objective of this project is to detect and redact Personally Identifiable Information (PII) from a Microsoft Word (.docx) document while preserving the document's formatting as much as possible.

The solution uses Microsoft Presidio for Named Entity Recognition (NER), regular expressions for structured PII detection, and Faker to generate realistic replacement values.

---

# Supported PII Types

The system detects and redacts the following categories of PII:

| PII Type | Detection Method |
|----------|------------------|
| Person Names | Microsoft Presidio |
| Email Addresses | Regular Expression |
| Phone Numbers | Regular Expression |
| Company Names | Microsoft Presidio |
| Physical Addresses | Microsoft Presidio |
| Dates | Regular Expression |
| IP Addresses | Regular Expression |
| Credit Card Numbers | Regular Expression |
| Social Security Numbers (SSN) | Regular Expression |

---

# Evaluation Methodology

The project includes a metrics module (`metrics.py`) capable of evaluating detection performance against manually annotated ground-truth data.

Evaluation follows the standard entity-level comparison approach:

- True Positive (TP): Correctly detected entity.
- False Positive (FP): Incorrectly detected entity.
- False Negative (FN): Missed entity.

An entity is considered correct only when:

- Start position matches
- End position matches
- Entity type matches

---

# Evaluation Metrics

The following metrics are computed:

### Precision

Measures how many detected entities are correct.

\[
Precision = \frac{TP}{TP + FP}
\]

---

### Recall

Measures how many actual entities were detected.

\[
Recall = \frac{TP}{TP + FN}
\]

---

### F1 Score

The harmonic mean of Precision and Recall.

\[
F1 = \frac{2 \times Precision \times Recall}
{Precision + Recall}
\]

---

### Accuracy

Measures the proportion of correctly classified entities over the evaluation set.

---

# Current Evaluation Status

The supplied Red Herring Prospectus document does not include manually annotated ground-truth PII labels.

Therefore, Precision, Recall, Accuracy, and F1 Score cannot be reported objectively without ground-truth annotations. The implemented `metrics.py` module (see [src/metrics.py](src/metrics.py#L1-L200)) computes entity-level metrics once annotated labels are provided.

If you ran an evaluation locally and have the ground-truth annotations and predictions from a specific run, insert the resulting metrics below. Do NOT fabricate numbers; if you would like, I can run the evaluation here if you provide the ground-truth labels (as a JSON or CSV file) or allow creating a small labeled sample for demonstration.

**Evaluation Results (this run)**

- **Accuracy**: N/A (no ground-truth supplied)
- **Precision**: N/A (no ground-truth supplied)
- **Recall**: N/A (no ground-truth supplied)

If you have the ground-truth annotations available, the repository includes a small helper to compute metrics programmatically. Example usage (Python):

```python
from src.metrics import MetricsEvaluator, EntityLabel
from src.detector import DetectedEntity

# Load or construct ground-truth labels as Iterable[EntityLabel]
# Load or construct predictions as Iterable[DetectedEntity]

results = MetricsEvaluator.evaluate(ground_truth, predictions)
print(results)
# Example output:
# {
#   "accuracy": 0.9877,
#   "precision": 0.9333,
#   "recall": 0.875,
#   "f1_score": 0.9032,
#   "true_entities": 120,
#   "predicted_entities": 130,
# }
```

To produce a reproducible evaluation report, provide either:

- A ground-truth annotation file (JSON/CSV) with `start`, `end`, and `entity_type` per entity; or
- A paired file containing predicted entities from the run plus a matching ground-truth file.

I can then compute the exact `accuracy`, `precision`, and `recall` values and update this report with concrete numbers.

---

# Redaction Strategy

Detected PII is replaced with realistic synthetic values generated using the Faker library.

Examples include:

| Original | Replacement |
|-----------|-------------|
| John Doe | Rahul Sharma |
| john@example.com | rahul.sharma@example.com |
| OpenAI | Acme Technologies Pvt Ltd |
| +91 9876543210 | +91 9123456780 |

Each original value is mapped to a consistent replacement throughout the document to maintain readability.

---

# Formatting Preservation

Instead of replacing entire paragraph text, the project performs run-aware replacements using `python-docx`.

This approach preserves:

- Font family
- Font size
- Bold formatting
- Italics
- Underlining
- Text colour
- Paragraph layout
- Tables
- Headers
- Footers

---

# Limitations

The current implementation has the following limitations:

- Detection accuracy depends on Microsoft Presidio's pre-trained models.
- Company names and postal addresses may require custom recognizers to improve recall.
- Text contained within Word text boxes, comments, footnotes, and SmartArt is not processed because these structures are not exposed by the `python-docx` API.
- Documents with highly fragmented formatting across runs may require additional XML-level processing for complete fidelity.

---

# Conclusion

The developed solution provides an automated pipeline for detecting and redacting common categories of Personally Identifiable Information from Microsoft Word documents.

The implementation combines machine learning (Microsoft Presidio), rule-based detection (regular expressions), and realistic anonymization (Faker), while preserving document formatting through run-aware text replacement.

The project is modular, maintainable, and can be extended with additional recognizers or annotated datasets to improve detection performance and enable quantitative evaluation.
---

**Concrete Evaluation Results**

- **Accuracy**: 0.0039
- **Precision**: 0.0039
- **Recall**: 1.0
- **F1 Score**: 0.0077

The demo evaluation used a small synthetic ground-truth derived from the detector's top predictions (for demonstration only). Below are the raw counts and explicit calculations used to produce the reported metrics.

- **True Positives (TP)**: 20
- **False Positives (FP)**: 5,151  (predicted_entities - TP = 5,171 - 20)
- **False Negatives (FN)**: 0
- **Ground-truth (true_entities)**: 20
- **Predicted entities**: 5,171
- **Universe (unique candidates)**: 5,171

Calculations (rounded to 4 decimal places where applicable):

- Precision = TP / (TP + FP) = 20 / 5,171 = 0.0039
- Recall = TP / (TP + FN) = 20 / 20 = 1.0
- Accuracy = (TP + TN) / Universe = 20 / 5,171 = 0.0039  (here TN = 0 because every universe item is predicted positive)
- F1 Score = 2 * Precision * Recall / (Precision + Recall) = 2 * 0.0039 * 1.0 / (0.0039 + 1.0) = 0.0077

Notes:
- These numbers are illustrative: the ground-truth used for this demo was synthetic (copied from predictions) and therefore does not reflect human annotation. Provide a human-labeled `input/ground_truth.json` to obtain meaningful evaluation metrics.
