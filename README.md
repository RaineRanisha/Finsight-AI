# FinSight AI

FinSight AI is a full-stack financial analytics platform that combines market data, technical indicators, machine-learning-based stock recommendations, and FinBERT-powered financial news sentiment analysis.

The system uses a React frontend, an Express/Node.js backend, a FastAPI Python ML service, and MongoDB for persistence. It supports authenticated stock analysis workflows, technical indicator computation, financial news retrieval, transformer-based sentiment analysis, and probabilistic BUY/HOLD/SELL recommendations.

> **Disclaimer:** FinSight AI is an educational and analytical project. It does not provide financial advice. Model outputs should not be used as the sole basis for investment decisions.

---

## Features

### Machine Learning Recommendations

FinSight AI generates probabilistic:

- BUY
- HOLD
- SELL

recommendations using a trained multi-class classification pipeline.

The recommendation response includes:

- predicted recommendation
- model confidence
- BUY probability
- HOLD probability
- SELL probability
- human-readable reasoning
- current market price

The training pipeline evaluates multiple tree-based models:

- Random Forest
- XGBoost
- LightGBM

Models are compared using chronological holdout evaluation, with **macro F1 score** used for model selection.

In the current training run, XGBoost was selected as the best model by macro F1 score.

---

### Technical Analysis

The ML pipeline uses engineered market features including:

- RSI
- MACD
- MACD signal line
- MACD histogram
- ATR
- ADX
- Stochastic Oscillator
- 1-day return
- 5-day return
- 20-day volatility
- distance from SMA20
- distance from SMA50
- distance from EMA20
- distance from 52-week high
- distance from 52-week low
- volume ratio
- Bollinger Band position
- RSI overbought flag
- RSI oversold flag
- MACD bullish flag

Market history is retrieved dynamically and transformed into the feature schema expected by the trained model.

---

### Financial News Sentiment Analysis

FinSight AI uses FinBERT for financial headline sentiment analysis.

Each headline is classified as:

- positive
- neutral
- negative

The sentiment subsystem supports:

- single-text sentiment analysis
- batch headline inference
- aggregate sentiment scoring
- positive/negative/neutral counts
- per-headline confidence scores
- historical analysis persistence

Live news is retrieved through the backend news service and cached in MongoDB to reduce repeated external API calls.

---

### Historical Sentiment Features

The training pipeline supports sentiment-derived features including:

- average daily sentiment
- sentiment standard deviation
- daily news count
- 3-day sentiment trend
- 5-day sentiment trend
- 20-day sentiment trend
- 5-day news volume
- 20-day news volume

These features are generated from historical financial news and aligned with market data during dataset construction.

> **Current limitation:** FinBERT sentiment analysis is operational, and the Python prediction service supports live sentiment feature construction. However, the deployed Node.js recommendation path does not yet consistently propagate live news-derived sentiment features into recommendation inference. Technical-feature-based recommendation inference remains operational.

---

### Authentication

Protected backend routes use JWT-based authentication.

Supported flows include:

- user registration
- user login
- authenticated API access
- protected analysis routes
- protected recommendation routes

---

### News Caching

Financial news is cached in MongoDB.

The cache layer:

- avoids unnecessary repeated API calls
- stores ticker-specific headlines
- expires stale cached news
- removes duplicate articles
- retains relevant article metadata

---

### Analysis History

Sentiment analysis results can be persisted for authenticated users.

Stored analysis data includes:

- ticker
- overall sentiment
- aggregate sentiment score
- positive count
- negative count
- neutral count
- per-headline results
- timestamps

---

## Architecture

```text
┌──────────────────────┐
│    React Frontend    │
│       Vite           │
└──────────┬───────────┘
           │
           │ HTTP / REST
           ▼
┌──────────────────────┐
│  Node.js / Express   │
│      Backend API     │
│                      │
│  - Authentication    │
│  - News Service      │
│  - Analysis Routes   │
│  - Recommendation    │
│  - MongoDB Access    │
└───────┬────────┬─────┘
        │        │
        │        └─────────────────┐
        │                          │
        ▼                          ▼
┌──────────────────┐      ┌──────────────────┐
│ FastAPI ML       │      │     MongoDB      │
│ Service          │      │                  │
│                  │      │ - Users          │
│ - FinBERT        │      │ - News Cache     │
│ - Indicators     │      │ - Analysis       │
│ - XGBoost        │      │   History        │
│ - Prediction     │      └──────────────────┘
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Market Data      │
│ + News Sources   │
└──────────────────┘
```

---

## Tech Stack

### Frontend

- React
- Vite
- Axios
- JavaScript
- CSS

### Backend

- Node.js
- Express.js
- MongoDB
- Mongoose
- JWT authentication
- Axios

### Machine Learning Service

- Python
- FastAPI
- pandas
- NumPy
- scikit-learn
- XGBoost
- LightGBM
- SHAP
- Hugging Face Transformers
- FinBERT
- yfinance
- joblib

---

## Project Structure

```text
finsight-ai/
│
├── client/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   ├── pages/
│   │   └── ...
│   ├── package.json
│   └── vite.config.js
│
├── server/
│   ├── controllers/
│   ├── middleware/
│   ├── models/
│   ├── routes/
│   ├── services/
│   ├── index.js
│   └── package.json
│
└── python-service/
    ├── app.py
    ├── indicators.py
    ├── sentiment.py
    ├── predict.py
    ├── predict_pipeline.py
    ├── build_dataset.py
    ├── train.py
    ├── tune_xgboost.py
    ├── requirements.txt
    │
    ├── data/
    │   ├── daily_sentiment.csv
    │   └── training.csv
    │
    └── models/
        └── recommendation_model.pkl
```

---

## Machine Learning Pipeline

### 1. Historical Data Preparation

Historical market data is combined with engineered technical features and historical sentiment information.

The dataset builder:

1. loads sentiment data
2. loads historical market data
3. computes technical indicators
4. aligns sentiment with market dates
5. creates rolling sentiment features
6. constructs future-return targets
7. exports the final training dataset

Example:

```bash
python build_dataset.py
```

---

### 2. Chronological Train/Test Split

The model uses a time-aware evaluation strategy rather than a random train/test split.

The current pipeline separates:

- training data: historical observations before 2024
- test data: observations from 2024 onward

This reduces direct temporal leakage between historical training observations and the future holdout period.

---

### 3. Model Comparison

The training pipeline compares:

- Random Forest
- XGBoost
- LightGBM

Evaluation includes:

- accuracy
- macro F1
- classification report
- confusion matrix
- average confidence

The best model is selected primarily by macro F1 score.

---

### 4. Hyperparameter Tuning

The project includes a dedicated XGBoost tuning workflow.

The tuning pipeline uses:

- `RandomizedSearchCV`
- `TimeSeriesSplit`
- macro F1 scoring
- final 2024+ chronological holdout evaluation

Run tuning with:

```bash
python tune_xgboost.py
```

The holdout set remains separate from the time-series cross-validation process used for hyperparameter search.

---

### 5. Model Persistence

The selected model is serialized with `joblib`.

Current inference model path:

```text
python-service/models/recommendation_model.pkl
```

The prediction service loads this artifact for live inference.

---

## Local Setup

### Prerequisites

Install:

- Node.js
- npm
- Python 3.12-compatible environment
- MongoDB or MongoDB Atlas

---

## 1. Clone the Repository

```bash
git clone <your-repository-url>
cd finsight-ai
```

---

## 2. Configure Environment Variables

Create the required environment files.

### Server Environment

Example:

```env
PORT=5001

MONGO_URI=your_mongodb_connection_string

JWT_SECRET=your_jwt_secret

NEWS_API_KEY=your_news_api_key

PYTHON_SERVICE_URL=http://127.0.0.1:8000
```

Do not commit real secrets.

---

## 3. Start the Python ML Service

Navigate to:

```bash
cd python-service
```

Create a virtual environment:

```bash
python3 -m venv venv
```

Activate it on macOS/Linux:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Start FastAPI:

```bash
python -m uvicorn app:app --port 8000
```

The service should be available at:

```text
http://127.0.0.1:8000
```

Health check:

```bash
curl http://127.0.0.1:8000/health
```

Expected response:

```json
{
  "status": "healthy"
}
```

---

## 4. Start the Node.js Backend

Open another terminal:

```bash
cd server
```

Install dependencies:

```bash
npm install
```

Start the backend:

```bash
npm run dev
```

The backend runs on port `5001`.

Depending on local IPv4/IPv6 resolution, use:

```text
http://localhost:5001
```

Health check:

```bash
curl http://localhost:5001/
```

Expected response:

```text
FinSight API running
```

---

## 5. Start the Frontend

Open another terminal:

```bash
cd client
```

Install dependencies:

```bash
npm install
```

Start Vite:

```bash
npm run dev
```

Open the local URL printed by Vite.

---

## API Overview

### Python ML Service

#### Health Check

```http
GET /health
```

---

#### Single Sentiment Analysis

```http
POST /analyze
```

Example body:

```json
{
  "text": "Apple reports strong quarterly growth"
}
```

---

#### Batch Sentiment Analysis

```http
POST /analyze-batch
```

Example body:

```json
{
  "headlines": [
    "Company reports record profits",
    "Shares fall after weak guidance"
  ]
}
```

---

#### Technical Indicators

```http
POST /indicators
```

Example body:

```json
{
  "ticker": "AAPL"
}
```

---

#### ML Prediction

```http
POST /predict
```

Example body:

```json
{
  "ticker": "AAPL",
  "news": [
    {
      "title": "Apple reports strong growth",
      "publishedAt": "2026-07-01T12:00:00Z"
    }
  ]
}
```

---

### Node.js Backend

#### Authentication

```http
POST /api/auth/register
POST /api/auth/login
```

---

#### Recommendation

```http
GET /api/recommend/:ticker
```

Requires JWT authentication.

Example:

```http
GET /api/recommend/AAPL
Authorization: Bearer <token>
```

Example response shape:

```json
{
  "recommendation": "SELL",
  "confidence": 46.53,
  "buyProbability": 26.1,
  "holdProbability": 27.36,
  "sellProbability": 46.53,
  "reasoning": [
    "Average True Range indicates high volatility",
    "Price rose over the last day",
    "Stochastic oscillator is in overbought territory",
    "Price is trading below its 20-day moving average"
  ],
  "ticker": "AAPL",
  "price": 308.63
}
```

---

#### Analysis

```http
GET /api/analysis/:ticker
```

Requires JWT authentication.

The analysis workflow supports persisted FinBERT sentiment results including:

- overall sentiment
- aggregate score
- class counts
- per-headline predictions

---

## Verified Local Smoke Test

The following components were verified together in local execution:

- FastAPI health endpoint
- Express backend
- JWT login
- authenticated recommendation endpoint
- trained recommendation model inference
- BUY/HOLD/SELL probabilities
- technical reasoning generation
- financial news retrieval
- FinBERT headline classification
- aggregate sentiment analysis
- MongoDB analysis persistence

Example checks:

```bash
curl http://127.0.0.1:8000/health
```

```bash
curl http://localhost:5001/
```

Authenticated recommendation:

```bash
TOKEN=$(curl -s -X POST http://localhost:5001/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"your-email","password":"your-password"}' \
  | node -pe 'JSON.parse(fs.readFileSync(0,"utf8")).token')

curl http://localhost:5001/api/recommend/AAPL \
  -H "Authorization: Bearer $TOKEN"
```

---

## Model Limitations

Financial market prediction is inherently noisy and non-stationary.

Important limitations include:

- historical relationships may not persist
- market regimes can change
- news APIs may return irrelevant articles
- ticker-string search can introduce noisy headlines
- transformer sentiment predictions can be incorrect
- multilingual headlines may reduce FinBERT reliability
- model confidence is not equivalent to real-world certainty
- transaction costs and slippage are not represented
- recommendation probabilities are model outputs, not calibrated guarantees
- live news-derived sentiment is not yet consistently propagated through the Node.js recommendation path

The model should therefore be treated as an analytical and educational system rather than a trading engine.

---

## Future Improvements

Potential improvements include:

- complete live sentiment-to-recommendation integration
- stronger ticker-aware news relevance filtering
- company-name and ticker alias resolution
- improved multilingual news handling
- probability calibration
- walk-forward validation
- regime-aware modeling
- transaction-cost-aware backtesting
- portfolio-level risk modeling
- scheduled model retraining
- model monitoring and drift detection
- production containerization
- automated CI/CD
- expanded API tests

---

## Security Notes

Before production deployment:

- rotate exposed development secrets
- use strong JWT secrets
- never commit `.env` files
- restrict CORS origins
- validate all external inputs
- rate-limit authentication and expensive ML endpoints
- use HTTPS
- secure MongoDB credentials
- configure external API timeouts
- add structured production logging

---

## Author

**Ranisha**

FinSight AI was developed as a full-stack financial analytics and machine learning project integrating:

- modern web development
- REST API architecture
- financial data engineering
- technical analysis
- transformer-based NLP
- supervised machine learning
- time-aware model evaluation

---

## License

This project is intended for educational and portfolio use.
