const { getQuote } = require("../services/quoteService");
const { getNews } = require("../services/newsService");
const { analyzeNews } = require("../services/sentimentService");
const { getIndicators } = require("../services/indicatorService");
const { getRecommendation } = require("../services/recommendationService");

const AnalysisHistory = require("../models/AnalysisHistory");

const getFullAnalysis = async (req, res) => {
  try {
    const ticker = req.params.ticker.toUpperCase();

    const quote = await getQuote(ticker);

    const news = await getNews(ticker);

    const sentiment = await analyzeNews(news);

    const indicators = await getIndicators(ticker);

    const recommendation = await getRecommendation(
      ticker,
      sentiment,
      indicators
    );

    await AnalysisHistory.create({
      user: req.user._id,
      ticker,
      overallSentiment: sentiment.overallSentiment,
      aggregateScore: sentiment.aggregateScore,
      positive: sentiment.positive,
      negative: sentiment.negative,
      neutral: sentiment.neutral,
      results: sentiment.results,
    });

    res.json({
      ticker,

      price: quote,

      news,

      sentiment,

      indicators,

      recommendation,
    });

  } catch (err) {
    console.error(err);
    res.status(500).json({
      message: err.message,
    });
  }
};

module.exports = {
  getFullAnalysis,
};