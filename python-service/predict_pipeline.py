import yfinance as yf
import pandas as pd

from indicators import add_indicators
from predict import predict_recommendation


def predict_pipeline(ticker: str):

    df = yf.download(
        ticker,
        period="2y",
        interval="1d",
        auto_adjust=True,
        progress=False,
    )

    if df.empty:
        raise ValueError(f"No data returned for ticker '{ticker}'")

    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    df.reset_index(inplace=True)

    df = add_indicators(df)

    latest = df.iloc[-1]
    current_price = float(latest["Close"])

    features = {
        "RSI": float(latest["RSI"]),
        "MACD": float(latest["MACD"]),
        "MACD_SIGNAL": float(latest["MACD_SIGNAL"]),
        "MACD_HIST": float(latest["MACD_HIST"]),

        "ATR": float(latest["ATR"]),
        "ADX": float(latest["ADX"]),
        "STOCH": float(latest["STOCH"]),

        "RETURN_1D": float(latest["RETURN_1D"]),
        "RETURN_5D": float(latest["RETURN_5D"]),

        "VOLATILITY20": float(latest["VOLATILITY20"]),

        "DIST_SMA20": float(latest["DIST_SMA20"]),
        "DIST_SMA50": float(latest["DIST_SMA50"]),
        "DIST_EMA20": float(latest["DIST_EMA20"]),

        "DIST_HIGH52": float(latest["DIST_HIGH52"]),
        "DIST_LOW52": float(latest["DIST_LOW52"]),

        # Sentiment/news features are not wired up to live data yet —
        # placeholder zeros until that pipeline exists.
        "avg_sentiment": 0.0,
        "sentiment_std": 0.0,
        "news_count": 0.0,

        "VOLUME_RATIO": float(latest["VOLUME_RATIO"]),
        "BB_POSITION": float(latest["BB_POSITION"]),

        "RSI_OVERBOUGHT": int(latest["RSI_OVERBOUGHT"]),
        "RSI_OVERSOLD": int(latest["RSI_OVERSOLD"]),
        "MACD_BULLISH": int(latest["MACD_BULLISH"]),

        "SENTIMENT_3D": 0.0,
        "SENTIMENT_5D": 0.0,
        "SENTIMENT_20D": 0.0,

        "NEWS_5D": 0.0,
        "NEWS_20D": 0.0,
    }

    result = predict_recommendation(features)

    return {
        **result,
        "ticker": ticker.upper(),
        "price": round(current_price, 2),
    }