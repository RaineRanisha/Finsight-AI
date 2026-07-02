# FinSight AI

FinSight AI is a full-stack stock analysis platform that combines technical indicators, financial news sentiment, and machine learning to provide a consolidated view of a stock.

Built as a course project to explore how quantitative analysis and NLP can be combined into a practical application.

## Features

- Live stock prices using Finnhub API
- Technical indicators (RSI, MACD, ADX, ATR, Bollinger Bands, SMA/EMA, Stochastic, etc.)
- Financial news sentiment analysis using FinBERT
- LightGBM-based Buy / Hold / Sell prediction
- Latest news aggregation
- JWT authentication
- Search history caching with MongoDB

## Tech Stack

**Frontend**
- React
- Vite
- Tailwind CSS

**Backend**
- Node.js
- Express.js
- MongoDB

**Machine Learning**
- Python
- FastAPI
- LightGBM
- FinBERT
- scikit-learn
- Pandas

## Project Structure

```
client/            React frontend
server/            Express backend
python-service/    ML models and FastAPI service
```

## Running the project

Start all three services separately.

### Backend

```bash
cd server
npm install
npm run dev
```

### Frontend

```bash
cd client
npm install
npm run dev
```

### Python Service

```bash
cd python-service

python -m venv venv
source venv/bin/activate

pip install -r requirements.txt

python app.py
```

## Machine Learning Pipeline

```
Historical Prices
        │
        ▼
Technical Indicators
        │
Historical News
        │
        ▼
FinBERT
        │
        ▼
Feature Engineering
        │
        ▼
LightGBM
        │
        ▼
Buy / Hold / Sell Prediction
```

## Notes

- The model was trained on historical S&P 500 data using technical indicators and engineered sentiment features.
- Live sentiment analysis is performed using FinBERT on recent news headlines.
- This project is intended for educational purposes and should not be used as financial advice.

## Future Improvements

- Live rolling sentiment features
- SHAP-based model explainability
- Portfolio tracking
- Cloud deployment

---

Built by **Ranisha** | IIT Kanpur