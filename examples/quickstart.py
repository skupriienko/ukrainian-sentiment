"""Runnable quickstart example for ukrainian-sentiment."""

from ukrainian_sentiment import analyze_sentiment, get_lexicon, score_text


def main() -> None:
    samples = [
        "Дуже гарна книга, щиро дякую!",
        "Це не поганий результат, все пройшло без проблем.",
        "На жаль, сервіс жахливий і доставка повільна.",
    ]
    for text in samples:
        res = analyze_sentiment(text)
        print(f"[{res.label} {res.score:+.2f}] {text}")
    print("Core lexicon entries:", len(get_lexicon("core")))
    print("Quick scalar score:", score_text("Товар не дуже гарний, проте без помилок."))


if __name__ == "__main__":
    main()
