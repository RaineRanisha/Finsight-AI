import os
import joblib
import pandas as pd

from sklearn.model_selection import RandomizedSearchCV
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    classification_report,
    confusion_matrix
)

from xgboost import XGBClassifier

# ==========================================================
# Load Dataset
# ==========================================================

print("Loading dataset...")

df = pd.read_csv("data/training.csv")

df["Date"] = pd.to_datetime(df["Date"])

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

train = df[df["Date"] < "2024-01-01"]
test = df[df["Date"] >= "2024-01-01"]

print(f"\nTraining rows: {len(train):,}")
print(f"Testing rows : {len(test):,}")

# ==========================================================
# Sample for tuning
# ==========================================================

print("\nSampling 200,000 rows for tuning...")

sample = train.sample(
    n=200000,
    random_state=42
)

X_sample = sample[FEATURES]
y_sample = sample[TARGET]

X_train = train[FEATURES]
y_train = train[TARGET]

X_test = test[FEATURES]
y_test = test[TARGET]

# ==========================================================
# Base Model
# ==========================================================

xgb = XGBClassifier(

    objective="multi:softprob",

    num_class=3,

    tree_method="hist",

    eval_metric="merror",

    random_state=42,

    n_jobs=-1

)

# ==========================================================
# Search Space
# ==========================================================

params = {

    "n_estimators": [150, 200, 300],

    "max_depth": [4, 6, 8, 10],

    "learning_rate": [0.01, 0.03, 0.05, 0.1],

    "subsample": [0.7, 0.8, 0.9, 1.0],

    "colsample_bytree": [0.6, 0.8, 1.0],

    "min_child_weight": [1, 3, 5]

}

# ==========================================================
# Random Search
# ==========================================================

search = RandomizedSearchCV(

    estimator=xgb,

    param_distributions=params,

    n_iter=12,

    cv=3,

    scoring="f1_macro",

    random_state=42,

    verbose=2,

    n_jobs=-1

)

print("\nStarting Hyperparameter Search...\n")

search.fit(

    X_sample,

    y_sample

)

print("\n======================================")
print("Best Parameters")
print("======================================")

print(search.best_params_)

# ==========================================================
# Retrain Best Model
# ==========================================================

print("\nRetraining on full training data...\n")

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

# ==========================================================
# Evaluate
# ==========================================================

pred = best.predict(X_test)

prob = best.predict_proba(X_test)

confidence = prob.max(axis=1)

print()

print("Average Confidence:", round(confidence.mean(), 4))

acc = accuracy_score(
    y_test,
    pred
)

f1 = f1_score(
    y_test,
    pred,
    average="macro"
)

print("\nAccuracy :", round(acc, 4))
print("Macro F1 :", round(f1, 4))

print("\nClassification Report\n")

print(classification_report(
    y_test,
    pred
))

print("\nConfusion Matrix\n")

print(confusion_matrix(
    y_test,
    pred
))

# ==========================================================
# Feature Importance
# ==========================================================

importance = pd.DataFrame({

    "Feature": FEATURES,

    "Importance": best.feature_importances_

})

importance = importance.sort_values(
    "Importance",
    ascending=False
)

print("\nFeature Importance\n")

print(importance)

# ==========================================================
# Save
# ==========================================================

os.makedirs(
    "models",
    exist_ok=True
)

joblib.dump(
    best,
    "models/tuned_xgboost.pkl"
)

joblib.dump(
    FEATURES,
    "models/features.pkl"
)

print("\nSaved: models/tuned_xgboost.pkl")