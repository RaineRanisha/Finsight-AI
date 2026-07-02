const axios = require("axios");
const News = require("../models/News");

const getNews = async (ticker) => {

  const upperTicker = ticker.toUpperCase();

  // -----------------------------
  // Check cache
  // -----------------------------

  const cached = await News.findOne({ ticker: upperTicker });

  if (cached) {

    const age =
      Date.now() - new Date(cached.createdAt).getTime();

    const SIX_HOURS =
      6 * 60 * 60 * 1000;

  if (age < SIX_HOURS) {
    return cached.headlines;
  }

  await News.deleteOne({ _id: cached._id });
}

  // -----------------------------
  // Fetch News
  // -----------------------------

  const response = await axios.get(
    "https://newsapi.org/v2/everything",
    {
      params: {
        q: upperTicker,
        language: "en",
        sortBy: "publishedAt",
        pageSize: 25,
        excludeDomains:
          "biztoc.com,zacks.com,benzinga.com",
        apiKey: process.env.NEWS_API_KEY,
      },
    }
  );

  const articles = response.data.articles || [];

  // -----------------------------
  // Remove duplicates
  // -----------------------------

  const uniqueArticles = [
    ...new Map(
      articles.map(article => [
        article.title,
        article
      ])
    ).values()
  ];

  // -----------------------------
  // Keep only useful articles
  // -----------------------------

  const headlines = uniqueArticles
    .filter(article => article.title)
    .slice(0, 20)
    .map(article => ({
      title: article.title,
      description: article.description,
      url: article.url,
      publishedAt: article.publishedAt,
      source: article.source?.name,
    }));

  // -----------------------------
  // Cache
  // -----------------------------

  await News.create({
    ticker: upperTicker,
    headlines,
  });

  return headlines;
};

module.exports = {
  getNews,
};