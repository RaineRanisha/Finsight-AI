const { getQuote } = require("../services/quoteService");
const { getNews } = require("../services/newsService");
const { analyzeNews } = require("../services/sentimentService");
const { getIndicators } = require("../services/indicatorService");
const {
  getRecommendation,
} = require("../services/recommendationService");

const AnalysisHistory = require("../models/AnalysisHistory");

const getFullAnalysis = async (req, res) => {
  try {

    const ticker = req.params.ticker.toUpperCase();

    const quote = await getQuote(ticker);

    const news = await getNews(ticker);

    const sentiment = await analyzeNews(news);

    const indicators = await getIndicators(ticker);

    const recommendation = await getRecommendation(ticker);
    const tech = indicators.indicators;

    let score = 0;
    const summary = [];

    // RSI
    if (tech.rsi > 52) {
      score++;
      summary.push("RSI indicates positive momentum.");
    } else if (tech.rsi < 48) {
      score--;
      summary.push("RSI indicates weak momentum.");
    } else {
      summary.push("RSI remains neutral.");
    }

    // MACD
    if (tech.macd.macd_line > tech.macd.signal_line) {
      score++;
      summary.push("MACD is above the signal line.");
    } else {
      score--;
      summary.push("MACD is below the signal line.");
    }

    // SMA50
    if (tech.sma50 && tech.currentPrice > tech.sma50) {
      score++;
      summary.push("Price is above the 50-day SMA.");
    } else {
      score--;
      summary.push("Price is below the 50-day SMA.");
    }

    // EMA20
    if (tech.ema20 && tech.currentPrice > tech.ema20) {
      score++;
    } else {
      score--;
    }

    // ADX
    if (tech.adx > 18) {
      if (score > 0) score++;
      else if (score < 0) score--;
      summary.push("Trend strength is improving.");
    } else {
      summary.push("Trend strength is limited.");
    }

    let outlook = "Neutral";

    if (score >= 4)
      outlook = "Strong Bullish";
    else if (score >= 2)
      outlook = "Bullish";
    else if (score <= -4)
      outlook = "Strong Bearish";
    else if (score <= -2)
      outlook = "Bearish";

    recommendation.marketOutlook = outlook;
    recommendation.technicalSummary = summary;

    await AnalysisHistory.create({
      user: req.user._id,
      ticker,

      overallSentiment:
        sentiment.overallSentiment,

      aggregateScore:
        sentiment.aggregateScore,

      positive:
        sentiment.positive,

      negative:
        sentiment.negative,

      neutral:
        sentiment.neutral,

      results:
        sentiment.results,
    });

    return res.json({

      ticker,

      price: quote,

      news: news.map((article) => ({

        title: article.title,

        description:
          article.description,

        url: article.url,

        source:
          article.source,

        publishedAt:
          article.publishedAt,

      })),

      sentiment,

      indicators: {

        currentPrice:
          indicators.current_price,

        dataPoints:
          indicators.data_points,

        ...indicators.indicators,

      },

      recommendation,

    });

  }

  catch (error) {

    console.error(error);

    if (
      error.message.includes("Invalid ticker")
    ) {

      return res.status(404).json({

        success: false,

        message:
          "Ticker not found.",

      });

    }

    return res.status(500).json({

      success: false,

      message:
        error.message,

    });

  }

};

module.exports = {
  getFullAnalysis,
};