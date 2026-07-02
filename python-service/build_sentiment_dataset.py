import pandas as pd
from sentiment import analyze_batch

news = pd.read_csv("data/historical_news.csv")

news["date"] = pd.to_datetime(news["date"], unit="s").dt.date

scores = []

BATCH = 16

for i in range(0, len(news), BATCH):
    batch = news.iloc[i:i+BATCH]

    result = analyze_batch(batch["headline"].tolist())

    for row, pred in zip(batch.itertuples(), result["results"]):
        score = 0

        if pred["label"] == "positive":
            score = pred["score"]

        elif pred["label"] == "negative":
            score = -pred["score"]

        scores.append({
            "ticker": row.ticker,
            "date": row.date,
            "sentiment": score
        })

    print(f"{min(i+BATCH,len(news))}/{len(news)}")

sentiment = pd.DataFrame(scores)

daily = (
    sentiment
    .groupby(["ticker","date"])["sentiment"]
    .mean()
    .reset_index()
)

daily.to_csv("data/daily_sentiment.csv", index=False)

print(daily.head())
print(daily.shape)