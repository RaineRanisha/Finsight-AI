import pandas as pd
import ta


def add_indicators(df):

    close = df["Close"]

    df["RSI"] = ta.momentum.RSIIndicator(
        close,
        window=14
    ).rsi()

    macd = ta.trend.MACD(close)

    df["MACD"] = macd.macd()

    df["MACD_SIGNAL"] = macd.macd_signal()

    df["MACD_HIST"] = macd.macd_diff()

    df["SMA20"] = close.rolling(20).mean()

    df["SMA50"] = close.rolling(50).mean()

    df["EMA20"] = close.ewm(
        span=20,
        adjust=False
    ).mean()

    df["ATR"] = ta.volatility.AverageTrueRange(
        high=df["High"],
        low=df["Low"],
        close=close
    ).average_true_range()

    df["ADX"] = ta.trend.ADXIndicator(
        high=df["High"],
        low=df["Low"],
        close=close
    ).adx()

    import numpy as np

    stoch = ta.momentum.StochasticOscillator(
        high=df["High"],
        low=df["Low"],
        close=close
    )

    df["STOCH"] = stoch.stoch()

    df["STOCH"] = (
        df["STOCH"]
        .replace([np.inf, -np.inf], np.nan)
        .fillna(50)
    )

    df["RETURN_1D"] = close.pct_change()

    df["RETURN_5D"] = close.pct_change(5)

    df["VOLATILITY20"] = (
        close
        .pct_change()
        .rolling(20)
        .std()
    )
    # ============================================
# Relative Volume
# ============================================

    df["VOLUME_RATIO"] = (
        df["Volume"] /
        df["Volume"].rolling(20).mean()
    )

    # ============================================
    # Bollinger Bands
    # ============================================

    bb = ta.volatility.BollingerBands(
        close=close,
        window=20
    )

    upper = bb.bollinger_hband()
    lower = bb.bollinger_lband()

    df["BB_POSITION"] = (
        (close - lower) /
        (upper - lower)
    )

    # ============================================
    # RSI Flags
    # ============================================

    df["RSI_OVERBOUGHT"] = (
        df["RSI"] > 70
    ).astype(int)

    df["RSI_OVERSOLD"] = (
        df["RSI"] < 30
    ).astype(int)

    # ============================================
    # MACD Bullish
    # ============================================

    df["MACD_BULLISH"] = (
        df["MACD"] >
        df["MACD_SIGNAL"]
    ).astype(int)

    df["DIST_SMA20"] = (
        close - df["SMA20"]
    ) / close

    df["DIST_SMA50"] = (
        close - df["SMA50"]
    ) / close

    df["DIST_EMA20"] = (
        close - df["EMA20"]
    ) / close

    rolling_high = close.rolling(252).max()

    rolling_low = close.rolling(252).min()

    df["DIST_HIGH52"] = (
        close - rolling_high
    ) / rolling_high

    df["DIST_LOW52"] = (
        close - rolling_low
    ) / rolling_low
    import numpy as np

    df = df.replace([np.inf, -np.inf], np.nan)

    # Fill missing values
    df = df.ffill()
    df = df.bfill()
    df = df.fillna(0)

    return df

def compute_all_indicators(prices, current_price):

    df = pd.DataFrame({
        "Close": prices
    })

    df["High"] = df["Close"]
    df["Low"] = df["Close"]

    # Dummy volume (API only has prices)
    df["Volume"] = 1

    # ==========================
    # Moving Averages
    # ==========================

    df["SMA20"] = ta.trend.sma_indicator(
        df["Close"],
        window=20
    )

    df["SMA50"] = ta.trend.sma_indicator(
        df["Close"],
        window=50
    )

    df["EMA20"] = ta.trend.ema_indicator(
        df["Close"],
        window=20
    )

    # ==========================
    # RSI
    # ==========================

    df["RSI"] = ta.momentum.rsi(
        df["Close"],
        window=14
    )

    # ==========================
    # MACD
    # ==========================

    macd = ta.trend.MACD(df["Close"])

    df["MACD"] = macd.macd()

    df["MACD_SIGNAL"] = macd.macd_signal()

    df["MACD_HIST"] = macd.macd_diff()

    # ==========================
    # ATR
    # ==========================

    atr = ta.volatility.AverageTrueRange(
        high=df["High"],
        low=df["Low"],
        close=df["Close"]
    )

    df["ATR"] = atr.average_true_range()

    # ==========================
    # ADX
    # ==========================

    adx = ta.trend.ADXIndicator(
        high=df["High"],
        low=df["Low"],
        close=df["Close"]
    )

    df["ADX"] = adx.adx()

    # ==========================
    # Stochastic
    # ==========================

    stoch = ta.momentum.StochasticOscillator(
        high=df["High"],
        low=df["Low"],
        close=df["Close"]
    )

    df["STOCH"] = stoch.stoch()

    # ==========================
    # Volatility
    # ==========================

    df["VOLATILITY20"] = (
        df["Close"]
        .pct_change()
        .rolling(20)
        .std()
    )

    # ==========================
    # Relative Volume
    # ==========================

    df["VOLUME_RATIO"] = (
        df["Volume"] /
        df["Volume"].rolling(20).mean()
    )

    df["VOLUME_RATIO"] = (
        df["VOLUME_RATIO"]
        .fillna(1)
    )

    # ==========================
    # Fill NaNs
    # ==========================

    df = df.ffill()
    df = df.bfill()
    df = df.fillna(0)

    last = df.iloc[-1]

    # ==========================
    # Trend
    # ==========================

    trend = "neutral"

    if current_price > last["SMA50"]:
        trend = "bullish"
    elif current_price < last["SMA50"]:
        trend = "bearish"

    # ==========================
    # Response
    # ==========================

    return {

        "sma20": round(float(last["SMA20"]), 2),

        "sma50": round(float(last["SMA50"]), 2),

        "ema20": round(float(last["EMA20"]), 2),

        "rsi": round(float(last["RSI"]), 2),

        "adx": round(float(last["ADX"]), 2),

        "atr": round(float(last["ATR"]), 2),

        "stoch": round(float(last["STOCH"]), 2),

        "volatility20": round(float(last["VOLATILITY20"]), 4),

        "volumeRatio": round(float(last["VOLUME_RATIO"]), 2),

        "macd": {

            "macd_line": round(float(last["MACD"]), 2),

            "signal_line": round(float(last["MACD_SIGNAL"]), 2),

            "histogram": round(float(last["MACD_HIST"]), 2)

        },

        "trend": trend

    }

