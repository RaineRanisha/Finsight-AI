import pandas as pd

print("Loading news...")

news = pd.read_csv("data/news_clean.csv")

universe = pd.read_csv("data/universe.csv")

tickers = set(universe["Ticker"])

news = news[
    news["ticker"].isin(tickers)
].copy()

news["date"] = pd.to_datetime(
    news["date"],
    errors="coerce"
).dt.date

news = news.dropna()

news.to_csv(
    "data/sp500_news.csv",
    index=False
)

