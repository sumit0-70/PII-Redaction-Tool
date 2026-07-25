# Enterprise Data Assignment – PII Redaction Tool

## Overview

This project detects Personally Identifiable Information (PII) in a Microsoft Word (.docx) document and replaces it with realistic fake values while preserving the document structure.

The tool processes the provided Red Herring Prospectus and generates a redacted copy.

---

## Features

Detects and anonymizes:

- Full Names
- Email Addresses
- Phone Numbers
- Company Names
- Physical Addresses
- Social Security Numbers (SSNs)
- Credit Card Numbers
- Dates of Birth
- IP Addresses

---

## Technologies

- Python 3.11+
- Microsoft Presidio
- spaCy
- Faker
- python-docx
- scikit-learn

---

## Installation

```bash
pip install -r requirements.txt
python -m spacy download en_core_web_lg
```

---

## Project Structure

```
enterprise-data-assignment/
│
├── input/
├── output/
├── src/
├── README.md
├── evaluation_report.md
└── requirements.txt
```

---

## Run

```bash
python src/main.py
```

The generated document will be available at:

```
output/Red_Herring_Prospectus_Redacted.docx
```

---

## Approach

The solution combines:

- Microsoft Presidio for PII detection
- spaCy Named Entity Recognition
- Regular expressions for structured entities
- Faker for generating realistic replacements

A mapping dictionary ensures that repeated occurrences of the same value are always replaced with the same fake value.

Example:

```
Rajesh Kumar
↓

John Smith

Appears again

↓

John Smith
```

---

## Limitations

- OCR images inside DOCX are not processed.
- Some complex postal addresses may be partially detected.
- Extremely uncommon names may occasionally be classified as organizations.

---

## Evaluation

The solution reports:

- Precision
- Recall
- Accuracy

The methodology is documented in `evaluation_report.md`.