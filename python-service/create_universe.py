import pandas as pd

URL = "https://raw.githubusercontent.com/datasets/s-and-p-500-companies/main/data/constituents.csv"

print("Downloading S&P 500 constituents...")

df = pd.read_csv(URL)

tickers = (
    df["Symbol"]
    .str.replace(".", "-", regex=False)
    .sort_values()
    .reset_index(drop=True)
)

tickers.to_frame(name="Ticker").to_csv(
    "data/universe.csv",
    index=False
)

print(f"Saved {len(tickers)} tickers.")