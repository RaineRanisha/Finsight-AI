// ======================================
// Recommendation Controller
// Calls Python AI service
// ======================================
// 
const axios = require("axios");
const News = require("../models/News");
const AnalysisHistory = require("../models/AnalysisHistory");

const analyzeTicker = async (req, res) => {
  const { ticker } = req.params;

  try {
    // Find cached news
    const news = await News.findOne({
      ticker: ticker.toUpperCase()
    });

    if (!news || news.headlines.length === 0) {
      return res.status(404).json({
        message: "No cached news found. Fetch news first."
      });
    }

    // Extract headlines
    const headlines = news.headlines.map(article => article.title);

    // Send headlines to FastAPI
    const response = await axios.post(
      `${process.env.PYTHON_SERVICE_URL}/analyze-batch`,
      {
        headlines
      }
    );

    // Save analysis
    const analysis = await AnalysisHistory.create({
      user: req.user._id,
      ticker: ticker.toUpperCase(),
      overallSentiment: response.data.overallSentiment,
      aggregateScore: response.data.aggregateScore,
      positive: response.data.positive,
      negative: response.data.negative,
      neutral: response.data.neutral,
      results: response.data.results
    });

    res.json(analysis);

  } catch (error) {
    console.error(error);

    res.status(500).json({
      message: error.message
    });
  }
};

module.exports = {
  analyzeTicker
};