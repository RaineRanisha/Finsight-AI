const axios = require("axios");
const { getNews } = require("./newsService");

const getRecommendation = async (ticker) => {
  const upperTicker = ticker.toUpperCase();

  // Reuse existing NewsAPI + MongoDB cache pipeline
  const news = await getNews(upperTicker);

  console.log("DEBUG RECOMMEND NEWS:", news.length, news.slice(0, 2));

  const response = await axios.post(
    `${process.env.PYTHON_SERVICE_URL}/predict`,
    {
      ticker: upperTicker,

      news: news.map((article) => ({
        title: article.title,
        publishedAt: article.publishedAt,
      })),
    }
  );

  return response.data;
};

module.exports = {
  getRecommendation,
};