// ======================================
// Recommendation Controller
// Calls Python AI service
// ======================================
// 
const axios = require("axios");
const AnalysisHistory = require("../models/AnalysisHistory");

const getRecommendation = async (req, res) => {
  try {
    const { ticker } = req.params;

    // Get latest sentiment analysis from MongoDB
    const analysis = await AnalysisHistory.findOne({
      user: req.user._id,
      ticker: ticker.toUpperCase(),
    }).sort({ createdAt: -1 });

    if (!analysis) {
      return res.status(404).json({
        message: "No sentiment analysis found. Run analysis first.",
      });
    }

    // Get technical indicators from Python service
    const indicatorsResponse = await axios.post(
      `${process.env.PYTHON_SERVICE_URL}/indicators`,
      {
        ticker: ticker.toUpperCase(),
      }
    );

    // Ask Python for recommendation
    const recommendationResponse = await axios.post(
      `${process.env.PYTHON_SERVICE_URL}/recommend`,
      {
        ticker: ticker.toUpperCase(),
        sentiment: {
          aggregate_score: analysis.aggregateScore,
        },
        indicators: {
          current_price: indicatorsResponse.data.current_price,
          ...indicatorsResponse.data.indicators,
        },
      }
    );

    res.json(recommendationResponse.data);
  } catch (error) {
    console.error(error.response?.data || error.message);

    res.status(500).json({
      message: "Recommendation failed",
      error: error.response?.data || error.message,
    });
  }
};

module.exports = {
  getRecommendation,
};