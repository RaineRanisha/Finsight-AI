import joblib
import pandas as pd
import numpy as np
from pathlib import Path

# ==========================================
# Paths
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = BASE_DIR / "models" / "lightgbm.pkl"
FEATURES_PATH = BASE_DIR / "models" / "features.pkl"

# ==========================================
# Globals
# ==========================================

_model = None
_features = None
_explainer = None

LABELS = {
    0: "SELL",
    1: "HOLD",
    2: "BUY",
}

# Human-readable phrasing for each feature, parameterized by whether
# the feature is currently pushing the prediction up or down.
# Each entry is (positive_phrase, negative_phrase).
FEATURE_EXPLANATIONS = {
    "RSI": ("RSI is elevated, suggesting strong momentum", "RSI is low, suggesting weak momentum"),
    "MACD": ("MACD is positive, a bullish signal", "MACD is negative, a bearish signal"),
    "MACD_SIGNAL": ("MACD signal line supports the trend", "MACD signal line is working against the trend"),
    "MACD_HIST": ("MACD histogram shows strengthening momentum", "MACD histogram shows weakening momentum"),
    "MACD_BULLISH": ("MACD line is above its signal line (bullish crossover)", "MACD line is below its signal line (bearish crossover)"),
    "ATR": ("Average True Range indicates high volatility", "Average True Range indicates low volatility"),
    "ADX": ("ADX indicates a strong prevailing trend", "ADX indicates a weak or absent trend"),
    "STOCH": ("Stochastic oscillator is in overbought territory", "Stochastic oscillator is in oversold territory"),
    "RETURN_1D": ("Price rose over the last day", "Price fell over the last day"),
    "RETURN_5D": ("Price has risen over the last 5 days", "Price has fallen over the last 5 days"),
    "VOLATILITY20": ("20-day volatility is elevated", "20-day volatility is low"),
    "VOLUME_RATIO": ("Trading volume is above its 20-day average", "Trading volume is below its 20-day average"),
    "BB_POSITION": ("Price is near the upper Bollinger Band", "Price is near the lower Bollinger Band"),
    "RSI_OVERBOUGHT": ("RSI is in overbought territory (>70)", "RSI is not overbought"),
    "RSI_OVERSOLD": ("RSI is in oversold territory (<30)", "RSI is not oversold"),
    "DIST_SMA20": ("Price is trading above its 20-day moving average", "Price is trading below its 20-day moving average"),
    "DIST_SMA50": ("Price is trading above its 50-day moving average", "Price is trading below its 50-day moving average"),
    "DIST_EMA20": ("Price is above its 20-day EMA", "Price is below its 20-day EMA"),
    "DIST_HIGH52": ("Price is near its 52-week high", "Price is well below its 52-week high"),
    "DIST_LOW52": ("Price is well above its 52-week low", "Price is near its 52-week low"),
    "avg_sentiment": ("Recent news sentiment is positive", "Recent news sentiment is negative"),
    "sentiment_std": ("News sentiment has been consistent", "News sentiment has been volatile"),
    "news_count": ("There has been elevated news coverage", "There has been limited news coverage"),
    "SENTIMENT_3D": ("3-day sentiment trend is positive", "3-day sentiment trend is negative"),
    "SENTIMENT_5D": ("5-day sentiment trend is positive", "5-day sentiment trend is negative"),
    "SENTIMENT_20D": ("20-day sentiment trend is positive", "20-day sentiment trend is negative"),
    "NEWS_5D": ("News volume has picked up over 5 days", "News volume has been quiet over 5 days"),
    "NEWS_20D": ("News volume has picked up over 20 days", "News volume has been quiet over 20 days"),
}

TOP_N_REASONS = 4

# ==========================================
# Load Model / Features / Explainer
# ==========================================

def load_model():
    global _model
    if _model is None:
        _model = joblib.load(MODEL_PATH)
    return _model


def load_features():
    global _features
    if _features is None:
        _features = joblib.load(FEATURES_PATH)
    return _features


def load_explainer():
    """
    Lazily build a SHAP TreeExplainer. Only imported/constructed on first
    real use, so a bad shap install can't break server startup or the
    other endpoints.
    """
    global _explainer
    if _explainer is None:
        import shap
        _explainer = shap.TreeExplainer(load_model())
    return _explainer


# ==========================================
# Explanation generation
# ==========================================

def _build_reasoning(X: pd.DataFrame, predicted_class_idx: int, features: list[str]):
    """
    Returns a list of short human-readable strings describing the top
    features that drove this specific prediction, using SHAP values
    from the actual trained model (not a rule-based heuristic).
    """
    try:
        explainer = load_explainer()
        shap_values = explainer.shap_values(X)  # shape: (1, n_features, n_classes)
        shap_values = np.asarray(shap_values)

        # Handle both (1, n_features, n_classes) and legacy list-of-arrays forms
        if shap_values.ndim == 3:
            contributions = shap_values[0, :, predicted_class_idx]
        else:
            contributions = shap_values[predicted_class_idx][0]

        order = np.argsort(-np.abs(contributions))[:TOP_N_REASONS]

        reasons = []
        for i in order:
            feat_name = features[i]
            contribution = contributions[i]
            phrase_pair = FEATURE_EXPLANATIONS.get(feat_name)

            if phrase_pair is None:
                # Fallback for any feature not in the phrase map
                direction = "supports" if contribution > 0 else "weighs against"
                reasons.append(f"{feat_name} {direction} this prediction")
                continue

            positive_phrase, negative_phrase = phrase_pair
            reasons.append(positive_phrase if contribution > 0 else negative_phrase)

        return reasons

    except Exception:
        # Reasoning is a nice-to-have — never let it break the core prediction.
        import traceback
       
        return []


# ==========================================
# Prediction
# ==========================================

def predict_recommendation(feature_dict):

    model = load_model()
    features = load_features()

    X = pd.DataFrame([feature_dict])

    missing = [f for f in features if f not in X.columns]
    if missing:
        raise ValueError(f"Missing features: {missing}")

    X = X[features].astype("float32")

    probabilities = model.predict_proba(X, num_threads=1)[0]
    prediction = model.predict(X, num_threads=1)[0]

    confidence = float(probabilities.max())

    reasoning = _build_reasoning(X, int(prediction), features)

    return {
        "recommendation": LABELS[int(prediction)],
        "confidence": round(confidence * 100, 2),
        "buyProbability": round(float(probabilities[2]) * 100, 2),
        "holdProbability": round(float(probabilities[1]) * 100, 2),
        "sellProbability": round(float(probabilities[0]) * 100, 2),
        "reasoning": reasoning,
    }


# ==========================================
# Test
# ==========================================

if __name__ == "__main__":

    features = load_features()
    dummy = {feature: 0.0 for feature in features}
    print(predict_recommendation(dummy))