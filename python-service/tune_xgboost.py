import os
import joblib
import pandas as pd

from sklearn.model_selection import (
    RandomizedSearchCV,
    TimeSeriesSplit
)

from sklearn.metrics import (
    accuracy_score,
    f1_score,
    classification_report,
    confusion_matrix
)

from xgboost import XGBClassifier


# ============================================
# Configuration
# ============================================

DATA_PATH = "data/training.csv"
MODEL_DIR = "models"

TEST_START = pd.Timestamp("2024-01-01")

FEATURES = [
    "RSI",
    "MACD",
    "MACD_SIGNAL",
    "MACD_HIST",

    "ATR",
    "ADX",
    "STOCH",

    "RETURN_1D",
    "RETURN_5D",

    "VOLATILITY20",

    "DIST_SMA20",
    "DIST_SMA50",
    "DIST_EMA20",

    "DIST_HIGH52",
    "DIST_LOW52",

    "avg_sentiment",
    "sentiment_std",
    "news_count",

    "VOLUME_RATIO",
    "BB_POSITION",

    "RSI_OVERBOUGHT",
    "RSI_OVERSOLD",

    "MACD_BULLISH",

    "SENTIMENT_3D",
    "SENTIMENT_5D",
    "SENTIMENT_20D",

    "NEWS_5D",
    "NEWS_20D"
]

TARGET = "TARGET"


# ============================================
# Load
# ============================================

print("Loading dataset...")

df = pd.read_csv(DATA_PATH)

df["Date"] = pd.to_datetime(
    df["Date"],
    errors="coerce"
)

if "TARGET_DATE" not in df.columns:
    raise ValueError(
        "TARGET_DATE missing. "
        "Run corrected build_dataset.py first."
    )

df["TARGET_DATE"] = pd.to_datetime(
    df["TARGET_DATE"],
    errors="coerce"
)

df = df.dropna(
    subset=[
        "Date",
        "TARGET_DATE",
        TARGET
    ]
).copy()


# ============================================
# Leakage-safe split
# ============================================

train = df[
    df["TARGET_DATE"] < TEST_START
].copy()

test = df[
    df["Date"] >= TEST_START
].copy()

# Critical for TimeSeriesSplit
train = (
    train
    .sort_values("Date")
    .reset_index(drop=True)
)

test = (
    test
    .sort_values("Date")
    .reset_index(drop=True)
)

print()
print(
    f"Training rows: {len(train):,}"
)

print(
    f"Testing rows : {len(test):,}"
)


# ============================================
# Tuning sample
# ============================================
#
# Do NOT random-sample across time.
# Keep a chronological subset.

MAX_TUNING_ROWS = 200_000

if len(train) > MAX_TUNING_ROWS:
    sample = train.iloc[
        -MAX_TUNING_ROWS:
    ].copy()
else:
    sample = train.copy()

print()
print(
    f"Tuning rows: {len(sample):,}"
)

X_sample = sample[FEATURES]
y_sample = (
    sample[TARGET]
    .astype(int)
)

X_train = train[FEATURES]
y_train = (
    train[TARGET]
    .astype(int)
)

X_test = test[FEATURES]
y_test = (
    test[TARGET]
    .astype(int)
)


# ============================================
# Base model
# ============================================

xgb = XGBClassifier(
    objective="multi:softprob",
    num_class=3,
    tree_method="hist",
    eval_metric="merror",
    random_state=42,
    n_jobs=-1
)


# ============================================
# Search space
# ============================================

params = {
    "n_estimators": [
        150,
        200,
        300
    ],

    "max_depth": [
        4,
        6,
        8,
        10
    ],

    "learning_rate": [
        0.01,
        0.03,
        0.05,
        0.1
    ],

    "subsample": [
        0.7,
        0.8,
        0.9,
        1.0
    ],

    "colsample_bytree": [
        0.6,
        0.8,
        1.0
    ],

    "min_child_weight": [
        1,
        3,
        5
    ]
}


# ============================================
# Time-aware CV
# ============================================

time_cv = TimeSeriesSplit(
    n_splits=3
)

search = RandomizedSearchCV(
    estimator=xgb,
    param_distributions=params,
    n_iter=12,
    cv=time_cv,
    scoring="f1_macro",
    random_state=42,
    verbose=2,
    n_jobs=-1,
    refit=True
)

print()
print(
    "Starting time-aware "
    "hyperparameter search..."
)

search.fit(
    X_sample,
    y_sample
)


# ============================================
# Best parameters
# ============================================

print()
print("=" * 60)
print("BEST PARAMETERS")
print("=" * 60)
print()
print(search.best_params_)

print()
print(
    "Best CV Macro F1:",
    round(
        search.best_score_,
        4
    )
)


# ============================================
# Retrain on full pre-test data
# ============================================

print()
print(
    "Retraining tuned XGBoost "
    "on full training data..."
)

best = XGBClassifier(
    **search.best_params_,
    objective="multi:softprob",
    num_class=3,
    tree_method="hist",
    eval_metric="merror",
    random_state=42,
    n_jobs=-1
)

best.fit(
    X_train,
    y_train
)


# ============================================
# Final untouched holdout
# ============================================

pred = best.predict(
    X_test
)

prob = best.predict_proba(
    X_test
)

confidence = prob.max(
    axis=1
)

acc = accuracy_score(
    y_test,
    pred
)

macro_f1 = f1_score(
    y_test,
    pred,
    average="macro"
)

print()
print("=" * 60)
print("FINAL 2024+ HOLDOUT")
print("=" * 60)

print()
print(
    "Accuracy:",
    round(acc, 4)
)

print(
    "Macro F1:",
    round(macro_f1, 4)
)

print(
    "Average Confidence:",
    round(
        confidence.mean(),
        4
    )
)

print()
print("Classification Report")
print()

print(
    classification_report(
        y_test,
        pred,
        digits=4
    )
)

print("Confusion Matrix")
print()

print(
    confusion_matrix(
        y_test,
        pred
    )
)


# ============================================
# Feature importance
# ============================================

importance = pd.DataFrame({
    "Feature": FEATURES,
    "Importance":
        best.feature_importances_
})

importance = importance.sort_values(
    "Importance",
    ascending=False
)

print()
print("Feature Importance")
print()
print(
    importance.to_string(
        index=False
    )
)


# ============================================
# Save tuned candidate
# ============================================

os.makedirs(
    MODEL_DIR,
    exist_ok=True
)

joblib.dump(
    best,
    os.path.join(
        MODEL_DIR,
        "tuned_xgboost.pkl"
    )
)

joblib.dump(
    FEATURES,
    os.path.join(
        MODEL_DIR,
        "features.pkl"
    )
)

joblib.dump(
    {
        "model_name":
            "Tuned XGBoost",
        "best_params":
            search.best_params_,
        "cv_macro_f1":
            search.best_score_,
        "holdout_macro_f1":
            macro_f1,
        "holdout_accuracy":
            acc,
        "test_start":
            str(TEST_START.date()),
        "class_mapping": {
            0: "SELL",
            1: "HOLD",
            2: "BUY"
        }
    },
    os.path.join(
        MODEL_DIR,
        "tuned_xgboost_metadata.pkl"
    )
)

importance.to_csv(
    os.path.join(
        MODEL_DIR,
        "tuned_xgboost_importance.csv"
    ),
    index=False
)

print()
print(
    "Saved:",
    "models/tuned_xgboost.pkl"
)