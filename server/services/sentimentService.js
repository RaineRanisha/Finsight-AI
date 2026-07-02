const axios = require("axios");

const analyzeNews = async (news) => {
  const headlines = news
    .map((item) => item.title)
    .filter(Boolean);

  if (headlines.length === 0) {
    return {
      overallSentiment: "neutral",
      aggregateScore: 0,
      positive: 0,
      negative: 0,
      neutral: 0,
      results: [],
    };
  }

  const response = await axios.post(
    `${process.env.PYTHON_SERVICE_URL}/analyze-batch`,
    {
      headlines,
    }
  );

  return response.data;
};

module.exports = {
  analyzeNews,
};