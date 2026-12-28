# Competitive Research: `ukrainian-sentiment`

## Executive Summary

Ukrainian sentiment analysis spans three distinct tiers: **raw open-source tone dictionaries** (`lang-uk/tone-dict-uk` and embedding expansions like `lang-uk/tonal-model`), **English-centric rule-based libraries** (`NLTK VADER`, `TextBlob`) that lack native Ukrainian lexicons, and **neural transformer encoders** (`Ukr-RoBERTa`, `XLM-RoBERTa`, `mBERT`) benchmarked on modern corpora such as **COSMUS** (UNLP 2025, `2025.unlp-1.18`) and **EmoBench-UA**.

`ukrainian-sentiment` bridges the gap for lightweight, deterministic, zero-dependency pipelines: a **5,477-unigram + 179-phrase + 43-modifier** curated lexicon cleaned of calques, Russianisms, and homoglyphs, paired with a pure-stdlib rule-based analyzer handling clause-bounded negations and all three Ukrainian apostrophe variants.

## Key Research Findings

1. **`lang-uk/tone-dict-uk` Is the Canonical Community Lexicon Baseline:** Maintained by the `lang-uk` initiative, [`lang-uk/tone-dict-uk`](https://github.com/lang-uk/tone-dict-uk) distributes a TSV tonal dictionary scored `-2` to `+2`, with embedding-based expansion experiments in [`lang-uk/tonal-model`](https://github.com/lang-uk/tonal-model). It provides raw words without a built-in negation/modifier Python analyzer.
2. **English Rule-Based Tools (`VADER`, `TextBlob`) Fail Out-of-the-Box on Ukrainian:** Neither `NLTK VADER` nor `TextBlob` ships native, curated Ukrainian sentiment lexicons. Passing raw Ukrainian text into standard `TextBlob` yields neutral (`0.0`) polarity unless a custom lexicon and Ukrainian negation rules are grafted on manually.
3. **`Ukr-RoBERTa` Leads on Code-Switched Ukrainian Social Media (`COSMUS`):** Shynkarov, Solopova, and Schmitt (*"Improving Sentiment Analysis for Ukrainian Social Media Code-Switching Data"*, UNLP 2025, [`2025.unlp-1.18`](https://aclanthology.org/2025.unlp-1.18/)) introduced the **COSMUS** corpus (12,224 texts) and showed that monolingual **Ukr-RoBERTa** (~0.73 micro-F1) consistently outperforms `mBERT` (~0.67) and few-shot `GPT-4o` (~0.70).
4. **Fine-Grained Emotion Benchmarks Complement Flat Polarity:** **EmoBench-UA** (arXiv) extends Ukrainian affective computing beyond binary polarity to discrete emotions (Joy, Anger, Fear, Disgust, Surprise, Sadness), highlighting where multi-class neural classifiers surpass scalar lexicons.
5. **Clause-Level Modifiers & Inflection Matter in Morphologically Rich Text:** Recent Ukrainian NLP studies (2024–2025) confirm that naive bag-of-words or translated English unigram lists break on double negatives / negations (`не поганий`) and inflected word forms—directly motivating `ukrainian-sentiment`'s 43 contextual modifiers, 179 multi-word phrases, and conservative inflection matching.
6. **Data Augmentation & Calibration Affect Transformer Stability:** UNLP 2025 findings note that naive back-translation harms Ukrainian sentiment performance, while LLM word-substitution yields modest gains (+2.2%) and post-hoc calibration improves confidence estimates—demonstrating the operational cost and tuning burden of neural pipelines compared to deterministic lexicons.

## Competitor Profiles

### [`lang-uk/tone-dict-uk`](https://github.com/lang-uk/tone-dict-uk) & [`lang-uk/tonal-model`](https://github.com/lang-uk/tonal-model)
- **Paradigm:** Community-maintained Ukrainian tonal dictionary (`tone-dict-uk.tsv`, scores `-2..+2`) and Word2Vec/LexVec expansion experiments.
- **Strengths:** Open community heritage, granular intensity scale (`-2, -1, 1, 2`), and simple TSV ingestion.
- **Gaps vs. `ukrainian-sentiment`:** No packaged zero-dependency Python analyzer, no built-in negation/intensifier/diminisher modifier rules, no multi-word phrase table, and no automatic apostrophe-variant handling.

### `NLTK VADER` & `TextBlob`
- **Paradigm:** Classic English rule-based/lexicon sentiment libraries widely used in tutorials and lightweight Python apps.
- **Strengths:** Well-known APIs, zero GPU requirements, fast execution for English social media (`VADER`).
- **Gaps vs. `ukrainian-sentiment`:** Lack native, curated Ukrainian sentiment lexicons and Ukrainian clause-bounded negation rules; fail silently on raw Ukrainian inputs.

### `Ukr-RoBERTa` (Vitalii Radchenko / `lang-uk` ecosystem)
- **Paradigm:** Monolingual Ukrainian RoBERTa transformer encoder fine-tuned for downstream classification.
- **Strengths:** State-of-the-art accuracy on nuanced, contextual, and code-switched Ukrainian social media (`COSMUS` benchmark: ~0.73 micro-F1).
- **Gaps vs. `ukrainian-sentiment`:** Requires PyTorch, Hugging Face Transformers, labeled fine-tuning data, and GPU/heavy CPU compute; opaque predictions compared to deterministic match traces.

### `XLM-RoBERTa` (Multilingual Transformer)
- **Paradigm:** Large multilingual masked language model covering 100 languages including Ukrainian.
- **Strengths:** Strong cross-lingual transfer and zero-shot generalization across mixed-language inputs.
- **Gaps vs. `ukrainian-sentiment`:** Large model footprint, high inference latency, and lower efficiency than monolingual `Ukr-RoBERTa` or zero-dependency rule-based scoring.

## Multi-Dimensional Comparison Matrix

| Dimension | `ukrainian-sentiment` | `lang-uk/tone-dict-uk` | `NLTK VADER` / `TextBlob` | `Ukr-RoBERTa` | `XLM-RoBERTa` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Native Ukrainian Coverage | `5,477` unigrams + `179` phrases | TSV (`-2..+2` scores) | None (English-only) | Monolingual pre-training | Multilingual (100 langs) |
| Runtime Dependencies | Zero (`dependencies = []`) | Raw TSV file | NLTK / TextBlob deps | PyTorch + Transformers | PyTorch + Transformers |
| Built-In Rule Analyzer | Yes (`analyze_sentiment()`) | No (data only) | English rules only | Neural inference | Neural inference |
| Negation / Intensifier Modifiers | `43` (`18` neg, `17` int, `8` dim) | None | English only | Learned attention | Learned attention |
| Apostrophe Variants (`'`, `’`, `ʼ`) | Built-in | Manual | N/A | Tokenizer-dependent | Tokenizer-dependent |
| Profanity Toggle | Yes (`include_profanity=False`) | No | No | N/A | N/A |
| Sarcasm / Nuance Accuracy | Low–moderate (lexicon limit) | Low | N/A | High (when fine-tuned) | High (when fine-tuned) |
| Code-Switching (`COSMUS`) | Partial (Ukrainian-focused) | Low | N/A | Best (~0.73 micro-F1) | Strong |
| Explainable Match Trace | Exact (`result.matches`) | Manual lookup | Token scores | Requires LIME / SHAP | Requires LIME / SHAP |
| Dual License Transparency | MIT (code) + CC BY-SA 4.0 (data) | Open repository | Apache-2.0 / MIT | Open weights | MIT |

## When Competitors Are Strictly Superior

- **Choose `Ukr-RoBERTa`** (fine-tuned on **COSMUS** or domain reviews) when you need **maximum classification F1** on sarcastic, nuanced, or Ukrainian–Russian code-switched social media text and can afford PyTorch/GPU hosting.
- **Choose `XLM-RoBERTa`** when building a **single multilingual pipeline** covering dozens of languages alongside Ukrainian with cross-lingual transfer.
- **Choose [`lang-uk/tone-dict-uk`](https://github.com/lang-uk/tone-dict-uk)** when you specifically want a **4-level intensity scale (`-2, -1, +1, +2`)** TSV dictionary as a feature input to classical ML models.
- **Choose `NLTK VADER` or `TextBlob`** when your input text is **English** rather than Ukrainian.

## Verified Primary Sources

1. `lang-uk/tone-dict-uk` — https://github.com/lang-uk/tone-dict-uk
2. `lang-uk/tonal-model` — https://github.com/lang-uk/tonal-model
3. Shynkarov, Solopova & Schmitt, *"Improving Sentiment Analysis for Ukrainian Social Media Code-Switching Data"* (COSMUS, UNLP 2025) — https://aclanthology.org/2025.unlp-1.18/
4. `brown-uk/dict_uk` (VESUM) — https://github.com/brown-uk/dict_uk
5. `stopwords-iso/stopwords-uk` — https://github.com/stopwords-iso/stopwords-uk
6. Stanford `Stanza` — https://stanfordnlp.github.io/stanza/
7. `skupriienko/Ukrainian-Stopwords` — https://github.com/skupriienko/Ukrainian-Stopwords

## Practical Hybrid Pipeline Guidance

### Tiered Cascade (Lexicon First, Transformer Escalation)
- Route high-volume, straightforward Ukrainian feedback through `ukrainian-sentiment` (`analyze_sentiment()`) at zero GPU cost and collect exact `result.matches` audit traces.
- Escalate only ambiguous, zero-score, mixed-polarity, or heavily code-switched texts to a fine-tuned `Ukr-RoBERTa` classifier.
- Always preserve negations (`не`, `ні`, `ані`, `нема`, `немає`) when preprocessing with `ukrainian-stopwords` (`keep_negations=True`).

### Data Quality & Hygiene Standards
- Source-of-truth files under `data/categories/*.txt` are UTF-8 (no BOM), NFC-normalized, lowercase, disjoint, and sorted with ASCII apostrophes (`'`).
- Machine-translation calques, Latin homoglyphs, Russianisms, and contradictory stems are excluded before deterministic compilation via `scripts/build_datasets.py`.
- CI enforces `python scripts/build_datasets.py --check`, `ruff check .`, `pyright`, and `pytest -v`.

### Summary Decision Checklist
- Zero-dependency, explainable Ukrainian sentiment with negation/apostrophe safety -> use **`ukrainian-sentiment`**.
- High-accuracy classification on sarcastic or code-switched social media -> use **`Ukr-RoBERTa`** (benchmarked on **COSMUS**).
- Multilingual 100-language single model -> use **`XLM-RoBERTa`**.
- Raw `-2..+2` TSV word scores -> use **`lang-uk/tone-dict-uk`**.

### Appendix: Future Research Directions
- Benchmarking `ukrainian-sentiment` precision/recall directly against the **COSMUS** Ukrainian-only subset as a zero-training baseline.
- Expanding colloquial and domain-specific multi-word phrases from annotated e-commerce and civic-feedback corpora.
- Evaluating hybrid pipelines combining `ukrainian-sentiment` polarity counts with `brown-uk/dict_uk` (VESUM) lemmatization as features for lightweight linear classifiers.
- Measuring apostrophe-normalization impact across Telegram, news, and product-review sources.
- Documenting clear migration paths for teams escalating from rule-based lexicons to calibrated `Ukr-RoBERTa` models.
- Maintaining separate MIT (code) and CC BY-SA 4.0 (data) licensing transparency in every release.
- Keeping `data/categories/*.txt` clean of Latin homoglyphs and duplicate stems via automated CI checks.
- Supporting optional `include_profanity=False` filtering across enterprise brand-monitoring workflows.
- Tracking annual UNLP Workshop (ACL Anthology) benchmarks for emerging Ukrainian sentiment datasets and evaluation protocols.
- Maintaining zero third-party runtime dependencies in `pyproject.toml`.
- Verifying deterministic JSON/CSV generation across Python 3.10 through 3.13.
- Preserving backward compatibility with root `sentiment_ua.csv` (`;`-delimited, no BOM).
- Keeping documentation compliant with strict reader-first architecture standards.
- Encouraging community contributions directly to modular category files under `data/categories/`.
- Highlighting explicit negation-preservation integration with `skupriienko/Ukrainian-Stopwords`.

### Appendix: Benchmark Reference Points
- **COSMUS (UNLP 2025, `2025.unlp-1.18`):** 12,224 Ukrainian/Russian/code-switched social media and review texts (`positive`, `negative`, `neutral`, `mixed`).
- **Ukr-RoBERTa:** ~0.73 micro-F1 on COSMUS vs. mBERT (~0.67) and few-shot GPT-4o (~0.70).
- **EmoBench-UA:** Crowdsourced Ukrainian discrete-emotion benchmark (Joy, Anger, Fear, Disgust, Surprise, Sadness, None).
- **Hybrid Lexicon + ML Pipelines:** Basyuk & Lomovatskyi (2025) demonstrate combining linguistic rules and dependency parsing with classical ML for domain reviews.

### Appendix: Methodology & Citation Hygiene
- Competitor comparisons cover real Ukrainian resources (`lang-uk/tone-dict-uk`, `lang-uk/tonal-model`, `Ukr-RoBERTa`, `XLM-RoBERTa`), classic English baselines (`NLTK VADER`, `TextBlob`), and peer-reviewed UNLP 2025 / ACL Anthology literature.
- No generic placeholder categories or off-domain packaging citations are used.
- Strengths of neural transformer models on sarcasm and code-switching are acknowledged explicitly.
- Zero runtime dependencies and deterministic explainability remain the core differentiators of `ukrainian-sentiment`.

### Appendix: Licensing & Governance
- Code (`src/ukrainian_sentiment/*.py`, `scripts/`, `tests/`, `example.py`): **MIT License** (`LICENSE-CODE.txt`).
- Data (`data/`, `sentiment_ua.csv`, `src/ukrainian_sentiment/data/`): **CC BY-SA 4.0** (`LICENSE-DATA.txt`).
- Dual licensing ensures permissive code reuse while keeping curated lexicon improvements open via share-alike.

### Appendix: Summary Table of Counts (v2.0)
- `positive_core`: `1,744` unigrams (`+1`)
- `negative_core`: `3,587` unigrams (`-1`)
- `positive_colloquial`: `46` unigrams (`+1`)
- `negative_colloquial`: `65` unigrams (`-1`)
- `negative_profanity`: `35` unigrams (`-1`, toggleable)
- `phrases_positive`: `80` phrases (`+1`)
- `phrases_negative`: `99` phrases (`-1`)
- `modifiers`: `43` (`18` negations, `17` intensifiers, `8` diminishers)
- `total_legacy_csv`: `5,656` entries (`sentiment_ua.csv`)
