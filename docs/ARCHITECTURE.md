# `ukrainian-sentiment` Architecture

## Overview

`ukrainian-sentiment` is a curated, linguistically categorized Ukrainian sentiment lexicon and zero-dependency rule-based analyzer (`dependencies = []`, Python 3.10+). It solves three chronic failure modes in Ukrainian opinion mining: English machine-translation calques, inconsistent Unicode apostrophes (`'`, `’`, `ʼ`), and inverted clause polarity caused by unmodeled negations (`не поганий`, `не гарний`).

The repository enforces a strict **single source of truth** under `data/categories/*.txt`, compiled deterministically by `scripts/build_datasets.py` into tiered CSVs (`data/sentiment_core.csv`, `data/sentiment_extended.csv`, `data/phrases_ua.csv`), machine-readable JSON (`data/sentiment_ua.json` and `src/ukrainian_sentiment/data/sentiment_ua.json`), and a backward-compatible semicolon CSV (`sentiment_ua.csv`).

## Dual-Plane Build & Runtime Architecture

```text
  [BUILD PLANE]  data/categories/*.txt (UTF-8, no BOM, NFC, lowercase, ASCII ')
                                   |
                                   v
                   scripts/build_datasets.py (--check in CI)
                                   |
         +-------------------------+-------------------------+
         v                         v                         v
  data/sentiment_*.csv    data/sentiment_ua.json    root sentiment_ua.csv
  data/phrases_ua.csv     src/.../sentiment_ua.json (5,656 legacy rows)
                                   |
  [RUNTIME PLANE]                  v
  Input Text ---> src/ukrainian_sentiment/_core.py (Zero-Dep Analyzer)
                  1. Normalize apostrophes (', ’, ʼ) & case
                  2. Match 179 multi-word phrases first
                  3. Split clause punctuation boundaries
                  4. Apply 43 modifiers (18 neg, 17 int, 8 dim)
                  5. Match core (5,331) / extended (5,477) unigrams
                                   |
                                   v
             Result(label, score, matches) | scalar score_text()
```

## Module & Dataset Responsibilities

| Path / Symbol | Count / Spec | Responsibility |
| :--- | :--- | :--- |
| `data/categories/positive_core.txt` | `1,744` entries | Standard literary/formal Ukrainian positive unigrams (`+1`). |
| `data/categories/negative_core.txt` | `3,587` entries | Standard literary/formal Ukrainian negative unigrams (`-1`). |
| `data/categories/positive_colloquial.txt` | `46` entries | Social-media/colloquial positive terms (`супер`, `класно`, `крутий`, `топ`, `кайф`, `вау`). |
| `data/categories/negative_colloquial.txt` | `65` entries | Social-media/colloquial negative terms (`відстій`, `треш`, `крінж`, `лажа`, `халтура`). |
| `data/categories/negative_profanity.txt` | `35` entries | Explicit profanity, toggleable via `include_profanity=False`. |
| `data/categories/phrases_positive.txt` | `80` phrases | Idiomatic positive multi-word expressions (`без проблем`, `щиро дякую`). |
| `data/categories/phrases_negative.txt` | `99` phrases | Idiomatic negative multi-word expressions (`на жаль`, `не рекомендую`). |
| `data/categories/{negations,intensifiers,diminishers}.txt` | `18 / 17 / 8` (`43`) | Contextual polarity flipping and magnitude scaling modifiers. |
| `scripts/build_datasets.py` | `--check` gate | Compiles disjoint NFC category lists into CSV and JSON artifacts deterministically. |
| `src/ukrainian_sentiment/_core.py` | `analyze_sentiment()`, `score_text()`, `get_lexicon()` | Zero-dependency rule-based analyzer supporting phrases, clause-bounded negations, modifiers, and conservative inflection matching. |

## Analyzer Scoring Pipeline

1. **Apostrophe Normalization:** Input text and lexicon entries are matched seamlessly across ASCII `'`, typographic `’`, and modifier letter `ʼ`.
2. **Multi-Word Phrase Precedence:** Idiomatic expressions (`без проблем`, `на жаль`, `не рекомендую`) are evaluated before unigrams so component words do not double-count or flip incorrectly.
3. **Clause Boundary Isolation:** Punctuation resets active modifier windows so a negation in clause A does not invert sentiment in clause B.
4. **Contextual Modifier Window:**
   - **Negations (`18`):** Flip polarity (`не гарний` -> negative, `не поганий` -> positive).
   - **Intensifiers (`17`):** Amplify polarity (`дуже гарний`, `надзвичайно надійний`).
   - **Diminishers (`8`):** Dampen polarity (`трохи сумний`, `частково`).
5. **Conservative Inflection Matching:** Handles common Ukrainian morphological endings without requiring an external lemmatizer or neural model.

## Licensing Separation

- **Code** (`src/ukrainian_sentiment/*.py`, `scripts/`, `tests/`, `example.py`): **MIT License** (`LICENSE-CODE.txt`).
- **Data** (`data/`, `sentiment_ua.csv`, `src/ukrainian_sentiment/data/`): **CC BY-SA 4.0** (`LICENSE-DATA.txt`).

## AIAG-VDA FMEA Table

| Failure Mode | Potential Effect | Severity | Cause | Occurrence | Detection | Mitigation |
| :--- | :--- | :---: | :--- | :---: | :--- | :--- |
| Upstream stopword removal strips negations | `не поганий` misclassified as negative | 9 | Using stopword list without `keep_negations=True` | 4 | Integration tests | Document `ukrainian-stopwords` `keep_negations=True` pattern in README |
| Mixed Unicode apostrophes (`'`, `’`, `ʼ`) | Missed lexicon match on valid words | 7 | Copy-pasted web/social text | 4 | Unit tests | Built-in apostrophe normalization in `_core.py` |
| Profanity leaks into formal reports | Brand/policy violation in analytics | 6 | Default extended tier includes profanity | 3 | API parameter guard | Expose `include_profanity=False` in `get_lexicon()` |
| Drift between `data/categories/` and CSV/JSON | Stale packaged lexicon | 7 | Manual edit to generated CSV | 2 | CI `build_datasets.py --check` | Regenerate exclusively via `scripts/build_datasets.py` |
| Sarcasm / code-switching misclassified | Lower F1 on ambiguous social posts | 6 | Inherent limit of rule-based lexicons | 4 | Benchmark awareness | Document transformer alternatives (`Ukr-RoBERTa`, `COSMUS`) in `When NOT to Use` |

## Integration with `ukrainian-stopwords`

```python
from ukrainian_stopwords import get_stopwords, remove_stopwords, tokenize_ukrainian
from ukrainian_sentiment import analyze_sentiment

stopwords = get_stopwords("core", keep_negations=True)
tokens = remove_stopwords(tokenize_ukrainian("Це не поганий товар"), stopwords=stopwords)
result = analyze_sentiment(" ".join(tokens))
```

## Operational Boundaries & Non-Goals

- **Not a Transformer Classifier:** Cannot reliably detect deep sarcasm, subtle irony, or heavy Ukrainian–Russian code-switching (`COSMUS` corpus tasks) where fine-tuned `Ukr-RoBERTa` or `XLM-RoBERTa` excels.
- **Not a Morphological Lemmatizer:** Uses conservative inflection matching rather than full dictionary lookup (`brown-uk/dict_uk` / VESUM).

## Verification Strategy

- `python scripts/build_datasets.py --check` verifies reproducible compilation from `data/categories/*.txt`.
- `ruff check .`, `pyright`, and `pytest -v` enforce formatting, typing, and unit/integration accuracy.

## Compatibility & Runtime Matrix

| Environment | Support | Notes |
| :--- | :--- | :--- |
| Python 3.10–3.13 | Primary | Zero third-party runtime dependencies (`dependencies = []`) |
| `pandas` / Raw CSV | Supported | `sentiment_ua.csv` (`;`-delimited, no BOM) or `data/sentiment_core.csv` |
| Typed API | Supported | Ships `py.typed`, verified with `pyright` |
| Offline / Air-Gapped | Supported | Packaged JSON via `importlib.resources` |

## Detailed Category Hygiene Rules

- Every entry in `data/categories/*.txt` is lowercase, UTF-8 without BOM, NFC-normalized, and uses ASCII apostrophes (`'`).
- Source lists are strictly disjoint so no word carries conflicting `+1` and `-1` polarity simultaneously.
- Profanity entries are isolated in `negative_profanity.txt` so callers can pass `include_profanity=False`.
- Multi-word phrases (`80` positive, `99` negative) live in separate files so unigram matching never splits idiomatic polarity.
- Contextual modifiers (`18` negations, `17` intensifiers, `8` diminishers) are curated independently from polarity lists.
- Legacy root `sentiment_ua.csv` (`5,656` entries) is regenerated automatically for backward compatibility with older scripts.
- Continuous integration runs `python scripts/build_datasets.py --check`, `ruff check .`, `pyright`, and `pytest -v`.
