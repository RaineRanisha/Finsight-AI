import os
import joblib
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    f1_score,
    classification_report,
    confusion_matrix
)

from sklearn.ensemble import (
    RandomForestClassifier
)

from xgboost import XGBClassifier
from lightgbm import LGBMClassifier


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
# Load dataset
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
        "Rebuild training.csv using the corrected "
        "build_dataset.py first."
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

missing_features = [
    feature
    for feature in FEATURES
    if feature not in df.columns
]

if missing_features:
    raise ValueError(
        f"Missing features: {missing_features}"
    )


# ============================================
# Leakage-safe chronological split
# ============================================
#
# Training rows are allowed only when their
# future target date is before the test period.
#
# This purges boundary observations whose label
# reaches into 2024.

train = df[
    df["TARGET_DATE"] < TEST_START
].copy()

test = df[
    df["Date"] >= TEST_START
].copy()

if train.empty:
    raise ValueError(
        "Training split is empty."
    )

if test.empty:
    raise ValueError(
        "Testing split is empty."
    )

print()
print("Training rows:", len(train))
print("Testing rows :", len(test))

print()
print(
    "Train date range:",
    train["Date"].min(),
    "->",
    train["Date"].max()
)

print(
    "Train target horizon ends:",
    train["TARGET_DATE"].max()
)

print(
    "Test date range:",
    test["Date"].min(),
    "->",
    test["Date"].max()
)


# ============================================
# Matrices
# ============================================

X_train = train[FEATURES]
y_train = train[TARGET].astype(int)

X_test = test[FEATURES]
y_test = test[TARGET].astype(int)

print()
print("Training target distribution:")
print(
    y_train
    .value_counts()
    .sort_index()
)

print()
print("Testing target distribution:")
print(
    y_test
    .value_counts()
    .sort_index()
)


# ============================================
# Models
# ============================================

models = {
    "Random Forest": RandomForestClassifier(
        n_estimators=200,
        max_depth=14,
        min_samples_leaf=5,
        random_state=42,
        n_jobs=-1
    ),

    "XGBoost": XGBClassifier(
        n_estimators=200,
        max_depth=8,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        objective="multi:softprob",
        num_class=3,
        eval_metric="merror",
        tree_method="hist",
        random_state=42,
        n_jobs=-1
    ),

    "LightGBM": LGBMClassifier(
        objective="multiclass",
        num_class=3,
        n_estimators=200,
        learning_rate=0.05,
        max_depth=8,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
        n_jobs=-1,
        verbose=-1
    )
}


# ============================================
# Train and evaluate
# ============================================

os.makedirs(
    MODEL_DIR,
    exist_ok=True
)

best_model = None
best_name = None
best_f1 = float("-inf")

results = []

for name, model in models.items():

    print()
    print("=" * 60)
    print(f"Training {name}")
    print("=" * 60)

    model.fit(
        X_train,
        y_train
    )

    pred = model.predict(X_test)

    probs = model.predict_proba(
        X_test
    )

    confidence = probs.max(axis=1)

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
    print(
        "Accuracy:",
        round(acc, 4)
    )

    print(
        "Macro F1:",
        round(macro_f1, 4)
    )

    print(
        "Average confidence:",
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

    results.append({
        "Model": name,
        "Accuracy": acc,
        "Macro_F1": macro_f1,
        "Average_Confidence":
            confidence.mean()
    })

    prediction_df = pd.DataFrame({
        "Prediction": pred,
        "Confidence": confidence,
        "True": y_test.values
    })

    prediction_df.to_csv(
        os.path.join(
            MODEL_DIR,
            f"{name.replace(' ', '_')}_predictions.csv"
        ),
        index=False
    )

    if macro_f1 > best_f1:
        best_f1 = macro_f1
        best_model = model
        best_name = name


# ============================================
# Results table
# ============================================

results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    "Macro_F1",
    ascending=False
)

print()
print("=" * 60)
print("MODEL COMPARISON")
print("=" * 60)
print()
print(
    results_df.to_string(
        index=False
    )
)

print()
print("Best Model:", best_name)
print(
    "Best Macro F1:",
    round(best_f1, 4)
)


# ============================================
# Feature importance
# ============================================

if hasattr(
    best_model,
    "feature_importances_"
):
    importance = pd.DataFrame({
        "Feature": FEATURES,
        "Importance":
            best_model.feature_importances_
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

    importance.to_csv(
        os.path.join(
            MODEL_DIR,
            "feature_importance.csv"
        ),
        index=False
    )


# ============================================
# Save actual winner
# ============================================

joblib.dump(
    best_model,
    os.path.join(
        MODEL_DIR,
        "recommendation_model.pkl"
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
        "model_name": best_name,
        "macro_f1": best_f1,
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
        "model_metadata.pkl"
    )
)

results_df.to_csv(
    os.path.join(
        MODEL_DIR,
        "model_comparison.csv"
    ),
    index=False
)

print()
print(
    "Saved:",
    "models/recommendation_model.pkl"
)

print(
    "Winner:",
    best_name
)