# Specification: `ukrainian-sentiment`

## Purpose
Provide a curated, linguistically categorized Ukrainian sentiment lexicon and zero-dependency rule-based sentiment analyzer (`ukrainian_sentiment`) supporting multi-word phrases, negation flipping, intensifier/diminisher scaling, and apostrophe variants.

## Scope & Data Model
- **Source of Truth**: `data/categories/*.txt` (UTF-8 without BOM, NFC-normalized, lowercase, disjoint).
- **Tiers & Modifiers**:
  - `core`: Standard literary/formal positive and negative unigrams.
  - `extended`: `core` plus colloquial expressions and optional profanity (`include_profanity=False` by default).
  - `phrases`: Multi-word positive and negative expressions (`data/phrases_ua.csv`).
  - `modifiers`: Negations, intensifiers, and diminishers.
- **Packaged Artifact**: `src/ukrainian_sentiment/data/sentiment_ua.json`.

## Public Python API
- `analyze_sentiment(text: str, *, tier="extended", include_profanity=False) -> SentimentResult`
- `score_text(text: str, *, tier="extended", include_profanity=False) -> float`
- `get_lexicon(tier="extended", *, include_phrases=False, include_profanity=False, apostrophe="all") -> dict[str, int]`

## Invariants & Constraints
1. Zero runtime dependencies (Python `>=3.10` stdlib only).
2. Deterministic, offline operation with no network calls.
3. `scripts/build_datasets.py --check` verifies parity between `data/categories/*.txt` and generated CSV/JSON outputs.
