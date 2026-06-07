<div align="center">

# 📑 fina_extractor_lib

### Deterministic Financial Document Extraction for AI Agents

<p align="center">
  <strong>The Ground Truth Acquisition Layer Behind FinBench</strong>
</p>

<p align="center">
  Extract • Normalize • Verify • Explain
</p>

<br>

<img src="assets/fina-extractor-banner.png" width="100%" alt="fina_extractor_lib Banner">

<br>

![PyPI](https://img.shields.io/pypi/v/fina-extractor-lib?style=for-the-badge)
![Python](https://img.shields.io/pypi/pyversions/fina-extractor-lib?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)
![FinBench](https://img.shields.io/badge/Built%20For-FinBench-blue?style=for-the-badge)
![Extraction](https://img.shields.io/badge/Financial-Extraction-success?style=for-the-badge)

</div>

---

# 🚀 Overview

`fina_extractor_lib` is a deterministic financial document extraction engine designed for enterprise-grade financial AI systems.

Built as a core package of **FinBench**, it transforms messy financial documents into structured, auditable, high-confidence business facts.

Instead of asking:

> "Can an LLM guess the right number?"

This package asks:

> "Can we prove this is the right number?"

---

# 🎯 Why It Exists

Financial filings are filled with traps:

❌ Duplicate metrics

❌ Footnotes

❌ Cross-page tables

❌ Inconsistent units

❌ Revenue vs Deferred Revenue

❌ GAAP vs Non-GAAP variants

❌ Narrative mentions that look like metrics

A naive extractor often chooses the wrong value.

`fina_extractor_lib` exists to eliminate that failure mode.

---

# 🏗 Architecture

```text
Financial Document
        │
        ▼
┌──────────────────────┐
│ Reader Layer         │
│ PDF / XLSX / HTML    │
│ DOCX / iXBRL / OCR   │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Normalization Layer  │
│ Numbers / Currency   │
│ Scale / Period       │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Metric Resolver      │
│ Candidate Scoring    │
│ Decoy Rejection      │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Evidence Graph       │
│ Cross-Source Voting  │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Guardrails           │
│ Confidence Checks    │
└──────────┬───────────┘
           │
           ▼
     ExtractResult
```

---

# ✨ Core Features

## 📄 Multi-Format Readers

Supports:

- PDF Tables
- PDF Text
- iXBRL
- XLSX
- DOCX
- HTML
- OCR Hook

---

## 🔢 Financial Number Normalization

Automatically handles:

```text
34,229      → 34229
(1,234)     → -1234
$2.4B       → 2400000000
€1.2M       → 1200000
```

Supports:

- Negative accounting formats
- Currency normalization
- Scale conversion
- Period context

---

## 🎯 Metric Resolution

Finds the correct metric among competing candidates.

Example:

```text
Revenue
Revenue Growth %
Deferred Revenue
Revenue Per Share
Adjusted Revenue
```

Correct metric selection is prioritized over broad guessing.

---

## 🧠 Hybrid Evidence Graph

One of the most powerful capabilities.

The extractor can compare:

- PDF Tables
- iXBRL Facts
- HTML Filings
- Spreadsheet Sources

and increase confidence when evidence agrees.

---

## 🛡 Guardrails & Reliability

Supports:

- Strict Mode
- Confidence Thresholds
- Numeric Bounds Validation
- Period Validation
- Structured Abstention

When confidence is low:

```python
{
    "status": "abstain"
}
```

instead of returning an incorrect value.

---

## 🔍 Explainability

Every extraction can provide:

- Candidate Rankings
- Confidence Scores
- Selection Reasoning
- Alternative Candidates
- Abstention Explanations

Making results fully auditable.

---

# ⚡ Quick Start

```bash
pip install fina_extractor_lib
```

```python
from extract_lib.pipeline import extract_metric_from_candidates

candidates = [
    {
        "row_header": "Net sales",
        "col_header": "2022",
        "value": "34,229",
        "source": "pdf_table"
    }
]

result = extract_metric_from_candidates(
    "revenue",
    candidates,
    period="2022",
    strict=True
)

print(result.value)
```

---

# 📊 Example Output

```python
ExtractResult(
    metric="revenue",
    value=34229.0,
    confidence=0.97,
    source="pdf_table",
    status="accepted"
)
```

---

# 📂 Package Structure

```text
src/
├── extract_lib/
│   ├── resolver.py
│   ├── evidence_graph.py
│   ├── guardrails.py
│   ├── pipeline.py
│   ├── benchmark.py
│   │
│   ├── readers/
│   ├── normalize/
│   └── registry/
│
└── fina_extractor_lib/
```

---

# 📈 Perfect For

- SEC Filing Analysis
- Financial RAG Systems
- Multi-Agent Finance Workflows
- Earnings Analysis
- Enterprise Financial AI
- Audit Pipelines
- Business Intelligence Systems

---

# 👨‍💻 Author

## Potheesh Vignesh K

Creator of **FinBench**

AI Multi-Agent Business Analyst System

---

# ⭐ Philosophy

> A confidently wrong number is more dangerous than no number at all.

`fina_extractor_lib` is designed to prefer explainable correctness over aggressive guessing.

---

<div align="center">

## Extract Facts, Not Guesses.

### The Financial Extraction Engine Behind FinBench.

</div>