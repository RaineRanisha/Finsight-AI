import requests
import pandas as pd
import time

API_KEY = "d8vc26hr01quam15qvsgd8vc26hr01quam15qvt0"

tickers = [
    "AAPL","MSFT","NVDA","GOOG","META",
    "AMZN","TSLA","AMD","NFLX","JPM",
    "V","MA","BAC","KO","PEP",
    "UNH","AVGO","CRM","ORCL","COST"
]

rows = []

for ticker in tickers:

    print("Downloading", ticker)

    url = (
        f"https://finnhub.io/api/v1/company-news?"
        f"symbol={ticker}"
        f"&from=2021-01-01"
        f"&to=2025-12-31"
        f"&token={API_KEY}"
    )

    news = requests.get(url).json()

    for article in news:

        rows.append({
            "ticker": ticker,
            "date": article["datetime"],
            "headline": article["headline"]
        })

    time.sleep(1)

df = pd.DataFrame(rows)

df.to_csv("data/historical_news.csv", index=False)

print(df.head())
print(df.shape)