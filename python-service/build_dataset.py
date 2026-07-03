import os
import numpy as np
import pandas as pd
from tqdm import tqdm

from indicators import add_indicators

PRICE_DIR = "data/prices"
SENTIMENT_FILE = "data/daily_sentiment.csv"
OUTPUT = "data/training.csv"

# Final untouched evaluation period
TEST_START = pd.Timestamp("2024-01-01")

# Prediction horizon
HORIZON = 5

print("Loading sentiment data...")

sentiment = pd.read_csv(SENTIMENT_FILE)

sentiment["date"] = pd.to_datetime(
    sentiment["date"],
    errors="coerce"
)

sentiment["ticker"] = (
    sentiment["ticker"]
    .astype(str)
    .str.upper()
    .str.strip()
)

training = []

files = sorted(os.listdir(PRICE_DIR))

print(f"Found {len(files):,} files.")

for file in tqdm(files):

    if not file.endswith(".csv"):
        continue

    ticker = (
        file
        .replace(".csv", "")
        .upper()
        .strip()
    )

    try:
        df = pd.read_csv(
            os.path.join(
                PRICE_DIR,
                file
            )
        )
    except Exception as e:
        print(f"Skipping {ticker}: {e}")
        continue

    if len(df) < 260:
        continue

    if "Date" not in df.columns:
        continue

    if "Close" not in df.columns:
        continue

    df["Date"] = pd.to_datetime(
        df["Date"],
        errors="coerce"
    )

    df = (
        df
        .dropna(subset=["Date", "Close"])
        .sort_values("Date")
        .reset_index(drop=True)
    )

    if len(df) < 260:
        continue

    # ============================================
    # Technical indicators
    # ============================================

    df = add_indicators(df)

    # ============================================
    # Merge daily sentiment
    # ============================================

    stock_news = sentiment[
        sentiment["ticker"] == ticker
    ].copy()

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

    for col in [
        "avg_sentiment",
        "sentiment_std",
        "news_count"
    ]:
        if col not in df.columns:
            df[col] = 0.0

        df[col] = (
            pd.to_numeric(
                df[col],
                errors="coerce"
            )
            .fillna(0.0)
        )

    # ============================================
    # Rolling sentiment features
    # Past/current information only
    # ============================================

    df["SENTIMENT_3D"] = (
        df["avg_sentiment"]
        .rolling(
            window=3,
            min_periods=1
        )
        .mean()
    )

    df["SENTIMENT_5D"] = (
        df["avg_sentiment"]
        .rolling(
            window=5,
            min_periods=1
        )
        .mean()
    )

    df["SENTIMENT_20D"] = (
        df["avg_sentiment"]
        .rolling(
            window=20,
            min_periods=1
        )
        .mean()
    )

    # ============================================
    # Rolling news features
    # ============================================

    df["NEWS_5D"] = (
        df["news_count"]
        .rolling(
            window=5,
            min_periods=1
        )
        .sum()
    )

    df["NEWS_20D"] = (
        df["news_count"]
        .rolling(
            window=20,
            min_periods=1
        )
        .sum()
    )

    # ============================================
    # Future 5-trading-day return
    # ============================================

    df["TARGET_DATE"] = (
        df["Date"]
        .shift(-HORIZON)
    )

    df["FUTURE_CLOSE"] = (
        df["Close"]
        .shift(-HORIZON)
    )

    df["FUTURE_RETURN"] = (
        df["FUTURE_CLOSE"] - df["Close"]
    ) / df["Close"]

    # Remove rows whose future outcome is unknown.
    # Critical: do NOT turn these into HOLD later.
    df = df.dropna(
        subset=[
            "TARGET_DATE",
            "FUTURE_RETURN"
        ]
    ).copy()

    if df.empty:
        continue

    # ============================================
    # Leakage-safe label thresholds
    # ============================================
    #
    # Thresholds are learned ONLY from outcomes
    # fully observable before TEST_START.
    #
    # This prevents 2024+ return distributions from
    # influencing historical training labels.

    threshold_source = df[
        df["TARGET_DATE"] < TEST_START
    ]["FUTURE_RETURN"]

    if len(threshold_source) < 100:
        continue

    buy_threshold = (
        threshold_source
        .quantile(0.70)
    )

    sell_threshold = (
        threshold_source
        .quantile(0.30)
    )

    # Class mapping:
    # 0 = SELL
    # 1 = HOLD
    # 2 = BUY

    df["TARGET"] = 1

    df.loc[
        df["FUTURE_RETURN"] >= buy_threshold,
        "TARGET"
    ] = 2

    df.loc[
        df["FUTURE_RETURN"] <= sell_threshold,
        "TARGET"
    ] = 0

    # Useful provenance/debugging columns
    df["Ticker"] = ticker
    df["BUY_THRESHOLD"] = buy_threshold
    df["SELL_THRESHOLD"] = sell_threshold

    training.append(df)

if not training:
    raise RuntimeError(
        "No training data was generated."
    )

training = pd.concat(
    training,
    ignore_index=True
)

# ============================================
# Clean numeric values
# ============================================

training = training.replace(
    [np.inf, -np.inf],
    np.nan
)

# Do NOT fill TARGET_DATE / future metadata blindly.
# Feature NaNs are handled here, while labels remain valid.
numeric_columns = (
    training
    .select_dtypes(include=[np.number])
    .columns
)

training[numeric_columns] = (
    training[numeric_columns]
    .fillna(0)
)

training = (
    training
    .sort_values(["Date", "Ticker"])
    .reset_index(drop=True)
)

# ============================================
# Save
# ============================================

os.makedirs(
    os.path.dirname(OUTPUT),
    exist_ok=True
)

training.to_csv(
    OUTPUT,
    index=False
)

print()
print("Training rows:", len(training))

print()
print("Target distribution:")
print(
    training["TARGET"]
    .value_counts()
    .sort_index()
)

print()
print("Date range:")
print(
    training["Date"].min(),
    "->",
    training["Date"].max()
)

print()
print("Saved to:", OUTPUT)