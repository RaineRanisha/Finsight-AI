const axios = require("axios");

const getQuote = async (ticker) => {
  try {
    const [quoteRes, profileRes, metricRes] = await Promise.all([
      axios.get("https://finnhub.io/api/v1/quote", {
        params: {
          symbol: ticker,
          token: process.env.FINNHUB_API_KEY,
        },
      }),

      axios.get("https://finnhub.io/api/v1/stock/profile2", {
        params: {
          symbol: ticker,
          token: process.env.FINNHUB_API_KEY,
        },
      }),

      axios.get("https://finnhub.io/api/v1/stock/metric", {
        params: {
          symbol: ticker,
          metric: "all",
          token: process.env.FINNHUB_API_KEY,
        },
      }),
    ]);

    const quote = quoteRes.data;
    const profile = profileRes.data;
    const metrics = metricRes.data.metric || {};

    return {
      ticker,

      companyName: profile.name || ticker,

      currentPrice: quote.c,

      previousClose: quote.pc,

      open: quote.o,

      high: quote.h,

      low: quote.l,

      change: +(quote.c - quote.pc).toFixed(2),

      percentChange: +(
        ((quote.c - quote.pc) / quote.pc) *
        100
      ).toFixed(2),

      volume: metrics["10DayAverageTradingVolume"] ?? null,

      marketCap: profile.marketCapitalization ?? null,

      peRatio: metrics.peNormalizedAnnual ?? null,

      beta: metrics.beta ?? null,

      week52High: metrics["52WeekHigh"] ?? null,

      week52Low: metrics["52WeekLow"] ?? null,
    };
  } catch (error) {
    throw new Error(
      `Failed to fetch quote for ${ticker}: ${
        error.response?.data?.error || error.message
      }`
    );
  }
};

module.exports = {
  getQuote,
};