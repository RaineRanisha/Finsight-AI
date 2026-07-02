import os
import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    classification_report,
    confusion_matrix
)

from sklearn.ensemble import (
    RandomForestClassifier,
    ExtraTreesClassifier
)

from xgboost import XGBClassifier
from lightgbm import LGBMClassifier

# ============================================
# Load Dataset
# ============================================

df = pd.read_csv("data/training.csv")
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
df["Date"] = pd.to_datetime(df["Date"])

train = df[
    df["Date"] < "2024-01-01"
]

test = df[
    df["Date"] >= "2024-01-01"
]

print()

print("Training rows:", len(train))

print("Testing rows :", len(test))

X_train = train[FEATURES]
y_train = train[TARGET]

X_test = test[FEATURES]
y_test = test[TARGET]

print("\nDataset Size:", len(df))

print("\nTarget Distribution:")

print(df[TARGET].value_counts())

# ============================================
# Train/Test Split
# ============================================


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
# Training
# ============================================

best_model = None

best_name = ""

best_f1 = -1

print("\n==============================")

for name, model in models.items():

    print(f"\nTraining {name}...\n")

    model.fit(X_train, y_train)

    pred = model.predict(X_test)
    probs = model.predict_proba(X_test)

    confidence = probs.max(axis=1)

    print()

    print(
        "Average confidence:",
        round(confidence.mean(),4)
    )

    acc = accuracy_score(y_test, pred)

    f1 = f1_score(
        y_test,
        pred,
        average="macro"
    )

    print("Accuracy:", round(acc,4))

    print("Macro F1:", round(f1,4))

    print("\nClassification Report\n")

    print(classification_report(y_test,pred))

    print("\nConfusion Matrix\n")

    print(confusion_matrix(y_test,pred))

    if f1 > best_f1:

        best_f1 = f1

        best_model = model

        best_name = name
    prediction_df = pd.DataFrame({

        "Prediction": pred,

        "Confidence": confidence,

        "True": y_test.values

    })

    prediction_df.to_csv(

        f"models/{name.replace(' ','_')}_predictions.csv",

        index=False

    )

print("\n==============================")

print("\nBest Model:", best_name)

print("Best Macro F1:", round(best_f1,4))

# ============================================
# Feature Importance
# ============================================

importance = pd.DataFrame({

    "Feature": FEATURES,

    "Importance": best_model.feature_importances_

})

importance = importance.sort_values(

    "Importance",

    ascending=False

)

print("\nFeature Importance\n")

print(importance)

# ============================================
# Save
# ============================================

os.makedirs("models", exist_ok=True)

# ============================================
# Save LightGBM
# ============================================

os.makedirs("models", exist_ok=True)

joblib.dump(
    models["LightGBM"],
    "models/lightgbm.pkl"
)

joblib.dump(
    FEATURES,
    "models/features.pkl"
)

print("\nLightGBM Model Saved!")
print("Features Saved!")