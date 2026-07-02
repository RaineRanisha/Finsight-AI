# =========================================
# FinBERT Sentiment Analysis Service
# =========================================
# 
from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline

print("Loading FinBERT model...")

tokenizer = AutoTokenizer.from_pretrained("ProsusAI/finbert")
model = AutoModelForSequenceClassification.from_pretrained("ProsusAI/finbert")

classifier = pipeline(
    "text-classification",
    model=model,
    tokenizer=tokenizer
)

print("FinBERT Loaded!")


def analyze_sentiment(text):
    result = classifier(text)[0]

    return {
        "label": result["label"],
        "score": round(result["score"], 4)
    }


def analyze_batch(headlines):

    outputs = classifier(
        headlines,
        batch_size=128,
        truncation=True
    )

    results = []

    positive = 0
    negative = 0
    neutral = 0

    total_score = 0

    for headline, out in zip(headlines, outputs):

        label = out["label"]

        score = round(float(out["score"]), 4)

        results.append({
            "headline": headline,
            "label": label,
            "score": score
        })

        if label == "positive":
            positive += 1
            total_score += score

        elif label == "negative":
            negative += 1
            total_score -= score

        else:
            neutral += 1

    overall = "neutral"

    if positive > negative:
        overall = "positive"

    elif negative > positive:
        overall = "negative"

    aggregate_score = round(
        total_score / max(len(headlines), 1),
        4
    )

    return {
        "overallSentiment": overall,
        "aggregateScore": aggregate_score,
        "positive": positive,
        "negative": negative,
        "neutral": neutral,
        "results": results
    }