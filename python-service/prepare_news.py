import pandas as pd

print("Loading analyst news...")

df = pd.read_csv("data/analyst_ratings_processed.csv")

df = df[["title","date","stock"]].copy()

df.rename(
    columns={
        "title":"headline",
        "stock":"ticker"
    },
    inplace=True
)

df["ticker"] = (
    df["ticker"]
    .astype(str)
    .str.upper()
)

df["date"] = pd.to_datetime(
    df["date"],
    utc=True,
    errors="coerce"
)

df = df.dropna()

df["date"] = df["date"].dt.date

df["headline"] = (
    df["headline"]
    .astype(str)
    .str.strip()
)

df = df[
    df["headline"] != ""
]

df = df.drop_duplicates(
    subset=[
        "ticker",
        "date",
        "headline"
    ]
)

df.to_csv(
    "data/news_clean.csv",
    index=False
)

print()

print(df.head())

print()

print("Rows:", len(df))

print("Unique tickers:", df["ticker"].nunique())

print("Saved data/news_clean.csv")