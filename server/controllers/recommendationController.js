const axios = require("axios");

const getRecommendation = async (req, res) => {
  try {
    const ticker = req.params.ticker.trim().toUpperCase();

    const recommendationResponse = await axios.post(
      `${process.env.PYTHON_SERVICE_URL}/predict`,
      {
        ticker,
      }
    );

    return res.json(recommendationResponse.data);
  } catch (error) {
    console.error(error.response?.data || error.message);

    const status = error.response?.status || 500;

    return res.status(status).json({
      message: "Recommendation failed",
      error:
        error.response?.data?.detail ||
        error.response?.data ||
        error.message,
    });
  }
};

module.exports = {
  getRecommendation,
};