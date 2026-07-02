// ======================================
// Recommendation Controller
// Calls Python AI service
// ======================================
// 

const axios = require('axios');
const News = require('../models/News');

// GET /api/news/:ticker
const getNews = async (req, res) => {
  const { ticker } = req.params;
  const upperTicker = ticker.toUpperCase();

  try {
    // Check cache first
    const cached = await News.findOne({ ticker: upperTicker });
    if (cached) {
      
      return res.json({ source: 'cache', data: cached.headlines });
    }

    // Fetch fresh from NewsAPI
    const response = await axios.get('https://newsapi.org/v2/everything', {
      params: {
        q: upperTicker,
        language: 'en',
        sortBy: 'publishedAt',
        pageSize: 10,
        apiKey: process.env.NEWS_API_KEY
      }
    });

    const articles = response.data.articles || [];

    const headlines = articles.map(a => ({
      title: a.title,
      description: a.description,
      url: a.url,
      publishedAt: a.publishedAt,
      source: a.source?.name
    }));

    // Store in MongoDB with TTL
    await News.create({ ticker: upperTicker, headlines });

    res.json({ source: 'api', data: headlines });
  } catch (error) {
    res.status(500).json({ message: error.message });
  }
};

module.exports = { getNews };