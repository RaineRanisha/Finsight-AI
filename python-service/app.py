import os

# Must be set before torch / lightgbm are imported anywhere.
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")


from typing import List, Optional

import yfinance as yf

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from sentiment import analyze_batch
from indicators import compute_all_indicators
from predict_pipeline import predict_pipeline


app = FastAPI(
    title="FinSight API",
    version="2.0.0"
)


# =====================================================
# Models
# =====================================================

class NewsItem(BaseModel):
    title: str
    publishedAt: Optional[str] = None


class PredictRequest(BaseModel):
    ticker: str
    news: List[NewsItem] = []


class BatchRequest(BaseModel):
    headlines: List[str]


class SingleRequest(BaseModel):
    text: str


class IndicatorsRequest(BaseModel):
    ticker: str


# =====================================================
# Health
# =====================================================

@app.get("/")
def root():
    return {
        "message": "FinSight API Running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


# =====================================================
# Single Sentiment
# =====================================================

@app.post("/analyze")
def analyze(req: SingleRequest):

    result = analyze_batch(
        [req.text]
    )

    return result["results"][0]


# =====================================================
# Batch Sentiment
# =====================================================

@app.post("/analyze-batch")
def analyze_batch_endpoint(
    req: BatchRequest
):

    return analyze_batch(
        req.headlines
    )


# =====================================================
# Technical Indicators
# =====================================================

@app.post("/indicators")
def indicators(
    req: IndicatorsRequest
):

    try:

        stock = yf.Ticker(
            req.ticker
        )

        history = stock.history(
            period="3mo"
        )

        if history.empty:
            raise HTTPException(
                status_code=404,
                detail="No historical data found"
            )

        close_prices = (
            history["Close"]
            .tolist()
        )

        current_price = close_prices[-1]

        indicator_values = (
            compute_all_indicators(
                close_prices,
                current_price
            )
        )

        return {
            "ticker":
                req.ticker.upper(),

            "current_price":
                round(current_price, 2),

            "data_points":
                len(close_prices),

            "indicators":
                indicator_values
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# =====================================================
# ML Prediction
# =====================================================

@app.post("/predict")
def predict(
    req: PredictRequest
):

    try:

        news = [
            {
                "title":
                    item.title,

                "publishedAt":
                    item.publishedAt
            }
            for item in req.news
        ]

        return predict_pipeline(
            ticker=req.ticker,
            news=news
        )

    except ValueError as e:

        raise HTTPException(
            status_code=404,
            detail=str(e)
        )

    except HTTPException:
        raise

    except Exception as e:

        import traceback

        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )