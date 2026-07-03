import os
import pandas as pd
from tqdm import tqdm

from sentiment import analyze_batch


# ============================================
# Configuration
# ============================================

INPUT = "data/historical_news.csv"
OUTPUT = "data/daily_sentiment.csv"
CACHE = "data/headline_sentiment.csv"

BATCH_SIZE = 128


# ============================================
# Load historical news
# ============================================

print("Loading historical news...")

news = pd.read_csv(INPUT)

required_columns = {
    "ticker",
    "date",
    "headline"
}

missing_columns = (
    required_columns
    - set(news.columns)
)

if missing_columns:
    raise ValueError(
        f"Missing columns: {sorted(missing_columns)}"
    )


# ============================================
# Clean
# ============================================

news["ticker"] = (
    news["ticker"]
    .astype(str)
    .str.upper()
    .str.strip()
)

news["headline"] = (
    news["headline"]
    .astype(str)
    .str.strip()
)

# Handle Unix timestamps safely
if pd.api.types.is_numeric_dtype(news["date"]):
    news["date"] = pd.to_datetime(
        news["date"],
        unit="s",
        errors="coerce",
        utc=True
    )
else:
    news["date"] = pd.to_datetime(
        news["date"],
        errors="coerce",
        utc=True
    )

news["date"] = (
    news["date"]
    .dt.tz_convert(None)
    .dt.normalize()
)

news = news.dropna(
    subset=[
        "ticker",
        "date",
        "headline"
    ]
)

news = news[
    news["headline"] != ""
].copy()

news = news.drop_duplicates(
    subset=[
        "ticker",
        "date",
        "headline"
    ]
)

print(
    f"News rows after cleaning: "
    f"{len(news):,}"
)


# ============================================
# Unique headline cache
# ============================================

unique_headlines = (
    news[["headline"]]
    .drop_duplicates()
    .reset_index(drop=True)
)

print(
    f"Unique headlines: "
    f"{len(unique_headlines):,}"
)

if os.path.exists(CACHE):

    cache = pd.read_csv(CACHE)

    if not {
        "headline",
        "sentiment"
    }.issubset(cache.columns):
        raise ValueError(
            f"{CACHE} has invalid columns."
        )

    cache = cache.drop_duplicates(
        subset=["headline"],
        keep="last"
    )

else:

    cache = pd.DataFrame(
        columns=[
            "headline",
            "sentiment"
        ]
    )


completed = set(
    cache["headline"]
    .astype(str)
)

remaining = unique_headlines[
    ~unique_headlines["headline"]
    .isin(completed)
].reset_index(drop=True)

print(
    f"Remaining headlines: "
    f"{len(remaining):,}"
)


# ============================================
# Run FinBERT
# ============================================

new_rows = []

for start in tqdm(
    range(
        0,
        len(remaining),
        BATCH_SIZE
    )
):

    batch = remaining.iloc[
        start:start + BATCH_SIZE
    ]

    headlines = (
        batch["headline"]
        .tolist()
    )

    result = analyze_batch(
        headlines
    )

    for item in result["results"]:

        label = (
            item["label"]
            .lower()
        )

        confidence = float(
            item["score"]
        )

        if label == "positive":
            signed_sentiment = confidence

        elif label == "negative":
            signed_sentiment = -confidence

        else:
            signed_sentiment = 0.0

        new_rows.append({
            "headline":
                item["headline"],

            "sentiment":
                signed_sentiment
        })


# ============================================
# Save/update cache
# ============================================

if new_rows:

    new_scores = pd.DataFrame(
        new_rows
    )

    cache = pd.concat(
        [
            cache,
            new_scores
        ],
        ignore_index=True
    )

    cache = cache.drop_duplicates(
        subset=["headline"],
        keep="last"
    )

cache.to_csv(
    CACHE,
    index=False
)

print(
    f"Cached headline scores: "
    f"{len(cache):,}"
)


# ============================================
# Merge sentiment back to news
# ============================================

news = news.merge(
    cache[
        [
            "headline",
            "sentiment"
        ]
    ],
    on="headline",
    how="left"
)

missing_scores = (
    news["sentiment"]
    .isna()
    .sum()
)

if missing_scores:
    raise ValueError(
        f"{missing_scores} news rows "
        "have no sentiment score."
    )


# ============================================
# Daily aggregation
# ============================================

daily = (
    news
    .groupby(
        [
            "ticker",
            "date"
        ],
        as_index=False
    )
    .agg(
        avg_sentiment=(
            "sentiment",
            "mean"
        ),

        sentiment_std=(
            "sentiment",
            "std"
        ),

        news_count=(
            "sentiment",
            "count"
        )
    )
)

daily["sentiment_std"] = (
    daily["sentiment_std"]
    .fillna(0.0)
)

daily = daily.sort_values(
    [
        "ticker",
        "date"
    ]
).reset_index(drop=True)


# ============================================
# Save
# ============================================

daily.to_csv(
    OUTPUT,
    index=False
)

print()
print("Finished!")
print()
print(daily.head())
print()
print(
    f"Daily rows: {len(daily):,}"
)
print(
    f"Unique tickers: "
    f"{daily['ticker'].nunique():,}"
)
print()
print(
    f"Saved to {OUTPUT}"
)