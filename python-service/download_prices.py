import os
import yfinance as yf
import pandas as pd
from tqdm import tqdm

SAVE_DIR = "data/prices"

os.makedirs(SAVE_DIR, exist_ok=True)

tickers = pd.read_csv("data/universe.csv")["Ticker"]

for ticker in tqdm(tickers):

    filename = f"{SAVE_DIR}/{ticker}.csv"

    if os.path.exists(filename):
        continue

    try:

        df = yf.download(
            ticker,
            period="10y",
            interval="1d",
            auto_adjust=True,
            progress=False,
            threads=True
        )

        if len(df) < 2000:
            continue

        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        df.reset_index(inplace=True)

        df.to_csv(
            filename,
            index=False
        )

    except Exception:
        continue

print("Done!")