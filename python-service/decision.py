from predict import predict_recommendation


def generate_recommendation(sentiment, indicators):

    current = indicators["current_price"]

    sma20 = indicators["sma20"]
    sma50 = indicators["sma50"]
    ema20 = indicators["ema20"]

    macd = indicators["macd"]

    features = {

        "RSI": indicators["rsi"],

        "MACD": macd["macd_line"],

        "MACD_SIGNAL": macd["signal_line"],

        "MACD_HIST": macd["histogram"],

        "DIST_SMA20": (current - sma20) / current,

        "DIST_SMA50": (current - sma50) / current,

        "DIST_EMA20": (current - ema20) / current,

        # We'll replace these with real historical returns later
        "RETURN_1D": 0,

        "RETURN_5D": 0,

        "ADX": indicators["adx"],

        "STOCH": indicators["stoch"]

    }

    prediction = predict_recommendation(features)

    reasons = []

    if sentiment["aggregate_score"] > 0.25:
        reasons.append("Positive news sentiment")

    elif sentiment["aggregate_score"] < -0.25:
        reasons.append("Negative news sentiment")

    if indicators["trend"] == "bullish":
        reasons.append("Long-term trend is bullish")
    else:
        reasons.append("Long-term trend is bearish")

    if indicators["rsi"] < 35:
        reasons.append("RSI indicates oversold conditions")

    elif indicators["rsi"] > 70:
        reasons.append("RSI indicates overbought conditions")

    if macd["macd_line"] > macd["signal_line"]:
        reasons.append("Bullish MACD crossover")
    else:
        reasons.append("Bearish MACD crossover")

    prediction["reasoning"] = reasons

    return prediction