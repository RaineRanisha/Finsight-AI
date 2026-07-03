import numpy as np
import pandas as pd
import yfinance as yf

from indicators import add_indicators
from predict import predict_recommendation
from sentiment import analyze_batch


# =====================================================
# Helpers
# =====================================================

def _signed_sentiment(
    label: str,
    score: float
) -> float:

    label = str(label).lower()
    score = float(score)

    if label == "positive":
        return score

    if label == "negative":
        return -score

    return 0.0


def _build_live_sentiment(
    market_dates: pd.Series,
    news: list
) -> pd.DataFrame:

    # ---------------------------------------------
    # Build one row per market date.
    #
    # This mirrors training:
    # price rows exist every trading day,
    # days without news become zero.
    # ---------------------------------------------

    sentiment_frame = pd.DataFrame({
        "Date": pd.to_datetime(
            market_dates,
            errors="coerce"
        )
    })

    sentiment_frame = (
        sentiment_frame
        .dropna(subset=["Date"])
        .drop_duplicates(subset=["Date"])
        .sort_values("Date")
        .reset_index(drop=True)
    )

    sentiment_frame["Date"] = (
        sentiment_frame["Date"]
        .dt.normalize()
    )

    # Default: no news
    sentiment_frame[
        "avg_sentiment"
    ] = 0.0

    sentiment_frame[
        "sentiment_std"
    ] = 0.0

    sentiment_frame[
        "news_count"
    ] = 0.0


    # ---------------------------------------------
    # No live news available
    # ---------------------------------------------

    if not news:

        return _add_rolling_sentiment(
            sentiment_frame
        )


    # ---------------------------------------------
    # Clean news
    # ---------------------------------------------

    news_df = pd.DataFrame(news)

    required = {
        "title",
        "publishedAt"
    }

    if not required.issubset(
        news_df.columns
    ):

        return _add_rolling_sentiment(
            sentiment_frame
        )


    news_df["title"] = (
        news_df["title"]
        .astype(str)
        .str.strip()
    )

    news_df["publishedAt"] = (
        pd.to_datetime(
            news_df["publishedAt"],
            errors="coerce",
            utc=True
        )
    )

    news_df = news_df.dropna(
        subset=[
            "title",
            "publishedAt"
        ]
    )

    news_df = news_df[
        news_df["title"] != ""
    ].copy()

    news_df = news_df.drop_duplicates(
        subset=["title"]
    )

    if news_df.empty:

        return _add_rolling_sentiment(
            sentiment_frame
        )


    # ---------------------------------------------
    # Convert timestamps to date
    # ---------------------------------------------

        # ---------------------------------------------
    # Map each news item to an available trading day
    # ---------------------------------------------

    news_df["PublicationDate"] = (
        news_df["publishedAt"]
        .dt.tz_convert(None)
        .dt.normalize()
    )

    trading_dates = (
        sentiment_frame[["Date"]]
        .drop_duplicates()
        .sort_values("Date")
        .copy()
    )

    news_df["PublicationDate"] = pd.to_datetime(
        news_df["PublicationDate"]
    ).astype("datetime64[ns]")

    trading_dates["Date"] = pd.to_datetime(
        trading_dates["Date"]
    ).astype("datetime64[ns]")

    news_df = pd.merge_asof(
        news_df.sort_values("PublicationDate"),
        trading_dates.sort_values("Date"),
        left_on="PublicationDate",
        right_on="Date",
        direction="forward"
    )

    # News newer than the latest downloaded market row:
    # attach it to the latest available trading day so live
    # inference does not silently discard current news.
    latest_market_date = trading_dates["Date"].max()

    news_df["Date"] = (
        news_df["Date"]
        .fillna(latest_market_date)
    )

    # ---------------------------------------------
    # FinBERT inference
    # ---------------------------------------------

    headlines = (
        news_df["title"]
        .tolist()
    )

    result = analyze_batch(
        headlines
    )

    predictions = result["results"]

    if len(predictions) != len(news_df):

        raise ValueError(
            "Sentiment result count does not "
            "match headline count."
        )


    signed_scores = []

    for pred in predictions:

        signed_scores.append(
            _signed_sentiment(
                pred["label"],
                pred["score"]
            )
        )


    news_df["sentiment"] = (
        signed_scores
    )


    # ---------------------------------------------
    # Aggregate per calendar publication date
    # ---------------------------------------------

    daily = (
        news_df
        .groupby(
            "Date",
            as_index=False
        )
        .agg(
            avg_sentiment=(
                "sentiment",
                "mean"
            ),

            sentiment_std=(
                "sentiment",
                "std"
            ),

            news_count=(
                "sentiment",
                "count"
            )
        )
    )

    daily["sentiment_std"] = (
        daily["sentiment_std"]
        .fillna(0.0)
    )


    # ---------------------------------------------
    # Merge onto trading dates
    #
    # This matches training semantics:
    # missing-news trading days -> zeros
    # ---------------------------------------------

    sentiment_frame = (
        sentiment_frame[
            ["Date"]
        ]
        .merge(
            daily,
            on="Date",
            how="left"
        )
    )

    for column in [
        "avg_sentiment",
        "sentiment_std",
        "news_count"
    ]:

        sentiment_frame[column] = (
            sentiment_frame[column]
            .fillna(0.0)
        )


    return _add_rolling_sentiment(
        sentiment_frame
    )


def _add_rolling_sentiment(
    df: pd.DataFrame
) -> pd.DataFrame:

    df = (
        df
        .sort_values("Date")
        .reset_index(drop=True)
    )


    # Same rolling semantics as training
    df["SENTIMENT_3D"] = (
        df["avg_sentiment"]
        .rolling(
            window=3,
            min_periods=1
        )
        .mean()
    )

    df["SENTIMENT_5D"] = (
        df["avg_sentiment"]
        .rolling(
            window=5,
            min_periods=1
        )
        .mean()
    )

    df["SENTIMENT_20D"] = (
        df["avg_sentiment"]
        .rolling(
            window=20,
            min_periods=1
        )
        .mean()
    )

    df["NEWS_5D"] = (
        df["news_count"]
        .rolling(
            window=5,
            min_periods=1
        )
        .sum()
    )

    df["NEWS_20D"] = (
        df["news_count"]
        .rolling(
            window=20,
            min_periods=1
        )
        .sum()
    )

    return df


# =====================================================
# Main Prediction Pipeline
# =====================================================

def predict_pipeline(
    ticker: str,
    news: list | None = None
):

    ticker = (
        ticker
        .upper()
        .strip()
    )

    if not ticker:

        raise ValueError(
            "Ticker cannot be empty."
        )


    # ---------------------------------------------
    # Download market history
    # ---------------------------------------------

    df = yf.download(
        ticker,
        period="2y",
        interval="1d",
        auto_adjust=True,
        progress=False,
    )

    if df.empty:

        raise ValueError(
            f"No data returned for ticker "
            f"'{ticker}'"
        )


    # ---------------------------------------------
    # Flatten yfinance columns
    # ---------------------------------------------

    if isinstance(
        df.columns,
        pd.MultiIndex
    ):

        df.columns = (
            df.columns
            .get_level_values(0)
        )


    df.reset_index(
        inplace=True
    )


    # ---------------------------------------------
    # Normalize date column
    # ---------------------------------------------

    if "Date" not in df.columns:

        raise ValueError(
            "Downloaded market data "
            "does not contain Date."
        )


    df["Date"] = pd.to_datetime(
        df["Date"],
        errors="coerce",
        utc=True
    )

    df["Date"] = (
        df["Date"]
        .dt.tz_convert(None)
        .dt.normalize()
    )

    df = df.dropna(
        subset=["Date"]
    )


    # ---------------------------------------------
    # Technical indicators
    # ---------------------------------------------

    df = add_indicators(df)

    if df.empty:

        raise ValueError(
            f"Unable to compute indicators "
            f"for '{ticker}'"
        )


    # ---------------------------------------------
    # Live sentiment features
    # ---------------------------------------------

    sentiment_features = (
        _build_live_sentiment(
            market_dates=df["Date"],
            news=news or []
        )
    )


    # ---------------------------------------------
    # Join sentiment onto market frame
    # ---------------------------------------------

    df = df.merge(
        sentiment_features,
        on="Date",
        how="left"
    )


    sentiment_columns = [
        "avg_sentiment",
        "sentiment_std",
        "news_count",
        "SENTIMENT_3D",
        "SENTIMENT_5D",
        "SENTIMENT_20D",
        "NEWS_5D",
        "NEWS_20D"
    ]

    for column in sentiment_columns:

        if column not in df.columns:
            df[column] = 0.0

        df[column] = (
            pd.to_numeric(
                df[column],
                errors="coerce"
            )
            .fillna(0.0)
        )


    # ---------------------------------------------
    # Latest row
    # ---------------------------------------------

    latest = df.iloc[-1]

    current_price = float(
        latest["Close"]
    )


    # ---------------------------------------------
    # Exact model feature vector
    # ---------------------------------------------

    features = {

        "RSI":
            float(latest["RSI"]),

        "MACD":
            float(latest["MACD"]),

        "MACD_SIGNAL":
            float(latest["MACD_SIGNAL"]),

        "MACD_HIST":
            float(latest["MACD_HIST"]),


        "ATR":
            float(latest["ATR"]),

        "ADX":
            float(latest["ADX"]),

        "STOCH":
            float(latest["STOCH"]),


        "RETURN_1D":
            float(latest["RETURN_1D"]),

        "RETURN_5D":
            float(latest["RETURN_5D"]),


        "VOLATILITY20":
            float(latest["VOLATILITY20"]),


        "DIST_SMA20":
            float(latest["DIST_SMA20"]),

        "DIST_SMA50":
            float(latest["DIST_SMA50"]),

        "DIST_EMA20":
            float(latest["DIST_EMA20"]),


        "DIST_HIGH52":
            float(latest["DIST_HIGH52"]),

        "DIST_LOW52":
            float(latest["DIST_LOW52"]),


        "avg_sentiment":
            float(
                latest["avg_sentiment"]
            ),

        "sentiment_std":
            float(
                latest["sentiment_std"]
            ),

        "news_count":
            float(
                latest["news_count"]
            ),


        "VOLUME_RATIO":
            float(
                latest["VOLUME_RATIO"]
            ),

        "BB_POSITION":
            float(
                latest["BB_POSITION"]
            ),


        "RSI_OVERBOUGHT":
            int(
                latest["RSI_OVERBOUGHT"]
            ),

        "RSI_OVERSOLD":
            int(
                latest["RSI_OVERSOLD"]
            ),

        "MACD_BULLISH":
            int(
                latest["MACD_BULLISH"]
            ),


        "SENTIMENT_3D":
            float(
                latest["SENTIMENT_3D"]
            ),

        "SENTIMENT_5D":
            float(
                latest["SENTIMENT_5D"]
            ),

        "SENTIMENT_20D":
            float(
                latest["SENTIMENT_20D"]
            ),


        "NEWS_5D":
            float(
                latest["NEWS_5D"]
            ),

        "NEWS_20D":
            float(
                latest["NEWS_20D"]
            ),
    }


    # ---------------------------------------------
    # Final safety check
    # ---------------------------------------------

    for name, value in features.items():

        if not np.isfinite(value):

            raise ValueError(
                f"Non-finite feature "
                f"{name}={value}"
            )


    # ---------------------------------------------
    # Model inference
    # ---------------------------------------------

    result = predict_recommendation(
        features
    )


    return {
        **result,

        "ticker":
            ticker,

        "price":
            round(
                current_price,
                2
            ),

        # Useful for debugging and proving that
        # live sentiment is genuinely connected.
        "sentimentFeatures": {

            "avgSentiment":
                round(
                    features[
                        "avg_sentiment"
                    ],
                    6
                ),

            "sentimentStd":
                round(
                    features[
                        "sentiment_std"
                    ],
                    6
                ),

            "newsCount":
                int(
                    features[
                        "news_count"
                    ]
                ),

            "sentiment3D":
                round(
                    features[
                        "SENTIMENT_3D"
                    ],
                    6
                ),

            "sentiment5D":
                round(
                    features[
                        "SENTIMENT_5D"
                    ],
                    6
                ),

            "sentiment20D":
                round(
                    features[
                        "SENTIMENT_20D"
                    ],
                    6
                ),

            "news5D":
                int(
                    features[
                        "NEWS_5D"
                    ]
                ),

            "news20D":
                int(
                    features[
                        "NEWS_20D"
                    ]
                ),
        }
    }