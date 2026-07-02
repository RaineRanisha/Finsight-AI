import os
import pandas as pd
from tqdm import tqdm
from sentiment import analyze_batch

INPUT = "data/sp500_news.csv"
CACHE = "data/headline_sentiment.csv"
OUTPUT = "data/daily_sentiment.csv"

BATCH_SIZE = 128

news = pd.read_csv(INPUT)

news["headline"] = news["headline"].astype(str)

########################################################################
# Unique headlines
########################################################################

unique = news[["headline"]].drop_duplicates()

print(f"Unique headlines: {len(unique):,}")

########################################################################
# Resume support
########################################################################

if os.path.exists(CACHE):

    done = pd.read_csv(CACHE)

    completed = set(done["headline"])

else:

    done = pd.DataFrame(columns=["headline", "sentiment"])

    completed = set()

remaining = unique[
    ~unique["headline"].isin(completed)
]

print(f"Remaining: {len(remaining):,}")

########################################################################
# Run FinBERT
########################################################################

rows = []

for i in tqdm(range(0, len(remaining), BATCH_SIZE)):

    batch = remaining.iloc[i:i+BATCH_SIZE]

    outputs = analyze_batch(
        batch["headline"].tolist()
    )

    for item in outputs["results"]:

        label = item["label"]
        score = item["score"]

        if label == "positive":
            sentiment = score

        elif label == "negative":
            sentiment = -score

        else:
            sentiment = 0

        rows.append({
            "headline": item["headline"],
            "sentiment": sentiment
        })

    if rows:

        pd.DataFrame(rows).to_csv(
            CACHE,
            mode="a",
            header=not os.path.exists(CACHE),
            index=False
        )

        rows = []

########################################################################
# Merge back
########################################################################

scores = pd.read_csv(CACHE)

news = news.merge(
    scores,
    on="headline",
    how="left"
)

########################################################################
# Daily aggregation
########################################################################

daily = (
    news
    .groupby(["ticker", "date"])
    .agg(
        avg_sentiment=("sentiment", "mean"),
        sentiment_std=("sentiment", "std"),
        news_count=("sentiment", "count")
    )
    .reset_index()
)

daily["sentiment_std"] = daily["sentiment_std"].fillna(0)

daily.to_csv(
    OUTPUT,
    index=False
)

print()
print("Finished!")
print(daily.head())
print(f"\nDaily rows: {len(daily):,}")