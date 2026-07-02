import os
import pandas as pd
from tqdm import tqdm

from indicators import add_indicators

PRICE_DIR = "data/prices"
SENTIMENT_FILE = "data/daily_sentiment.csv"
OUTPUT = "data/training.csv"

sentiment = pd.read_csv(SENTIMENT_FILE)

sentiment["date"] = pd.to_datetime(
    sentiment["date"]
)

training = []

files = sorted(os.listdir(PRICE_DIR))

for file in tqdm(files):

    if not file.endswith(".csv"):
        continue

    ticker = file.replace(".csv", "")

    try:

        df = pd.read_csv(
            os.path.join(
                PRICE_DIR,
                file
            )
        )

    except:
        continue

    if len(df) < 260:
        continue

    df["Date"] = pd.to_datetime(df["Date"])

    df = add_indicators(df)

    stock_news = sentiment[
        sentiment["ticker"] == ticker
    ].copy()

    stock_news["date"] = pd.to_datetime(
        stock_news["date"]
    )

    df = df.merge(
        stock_news,
        left_on="Date",
        right_on="date",
        how="left"
    )

    df.drop(
        columns=["ticker", "date"],
        inplace=True,
        errors="ignore"
    )

    df["avg_sentiment"] = (
        df["avg_sentiment"]
        .fillna(0)
    )

    df["sentiment_std"] = (
        df["sentiment_std"]
        .fillna(0)
    )

    df["news_count"] = (
        df["news_count"]
        .fillna(0)
    )
    # ============================================
    # Rolling Sentiment
    # ============================================

    df["SENTIMENT_3D"] = (
        df["avg_sentiment"]
        .rolling(3)
        .mean()
    )

    df["SENTIMENT_5D"] = (
        df["avg_sentiment"]
        .rolling(5)
        .mean()
    )

    df["SENTIMENT_20D"] = (
        df["avg_sentiment"]
        .rolling(20)
        .mean()
    )

    # ============================================
    # Rolling News
    # ============================================

    df["NEWS_5D"] = (
        df["news_count"]
        .rolling(5)
        .sum()
    )

    df["NEWS_20D"] = (
        df["news_count"]
        .rolling(20)
        .sum()
    )

    future = df["Close"].shift(-5)

    future_return = (
        future - df["Close"]
    ) / df["Close"]

    buy = future_return.quantile(0.70)

    sell = future_return.quantile(0.30)

    df["TARGET"] = 1

    df.loc[
        future_return >= buy,
        "TARGET"
    ] = 2

    df.loc[
        future_return <= sell,
        "TARGET"
    ] = 0

    training.append(df)

training = pd.concat(
    training,
    ignore_index=True
)

import numpy as np

training = training.replace([np.inf, -np.inf], np.nan)

training = training.fillna(0)

training.to_csv(
    OUTPUT,
    index=False
)



print("Training rows:", len(training))

print()

print(training["TARGET"].value_counts())

print()

print(training.head())

print()

print("Saved to data/training.csv")