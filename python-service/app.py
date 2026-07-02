import os
# Must be set before torch / lightgbm are imported anywhere in the process.
# Prevents OpenMP thread-pool conflicts between torch (FinBERT) and LightGBM,
# which is the classic cause of a segfault-with-no-traceback in this exact setup.
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List

import yfinance as yf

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

class PredictRequest(BaseModel):
    ticker: str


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
    return {"message": "FinSight API Running"}


@app.get("/health")
def health():
    return {"status": "healthy"}


# =====================================================
# Single Sentiment
# =====================================================

@app.post("/analyze")
def analyze(req: SingleRequest):

    result = analyze_batch([req.text])

    return result["results"][0]


# =====================================================
# Batch Sentiment
# =====================================================

@app.post("/analyze-batch")
def analyze_batch_endpoint(req: BatchRequest):

    return analyze_batch(req.headlines)


# =====================================================
# Technical Indicators
# =====================================================

@app.post("/indicators")
def indicators(req: IndicatorsRequest):

    try:

        stock = yf.Ticker(req.ticker)

        history = stock.history(period="3mo")

        if history.empty:

            raise HTTPException(
                status_code=404,
                detail="No historical data found"
            )

        close_prices = history["Close"].tolist()

        current_price = close_prices[-1]

        indicator_values = compute_all_indicators(
            close_prices,
            current_price
        )

        return {

            "ticker": req.ticker.upper(),

            "current_price": round(current_price, 2),

            "data_points": len(close_prices),

            "indicators": indicator_values

        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# =====================================================
# ML Prediction
# =====================================================

@app.post("/predict")
def predict(req: PredictRequest):

    

    try:
        return predict_pipeline(req.ticker)

    except Exception as e:
        import traceback
        
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )