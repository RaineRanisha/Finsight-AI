const Portfolio = require('../models/Portfolio');
const { getQuote } = require('../services/quoteService');

// GET /api/portfolio
const getPortfolio = async (req, res) => {
  try {
    let portfolio = await Portfolio.findOne({ user: req.user._id });
    if (!portfolio) {
      return res.json({ holdings: [], totalInvested: 0, totalCurrentValue: 0, totalPnL: 0 });
    }

    let totalInvested = 0;
    let totalCurrentValue = 0;

    const enriched = await Promise.all(
      portfolio.holdings.map(async (h) => {
        const quote = await getQuote(h.ticker);
        const livePrice = quote.currentPrice;
        const invested = h.quantity * h.avgBuyPrice;
        const currentValue = livePrice ? h.quantity * livePrice : null;
        const pnl = currentValue ? +(currentValue - invested).toFixed(2) : null;
        const pnlPercent = pnl ? +((pnl / invested) * 100).toFixed(2) : null;

        totalInvested += invested;
        if (currentValue) totalCurrentValue += currentValue;

        return {
          ticker: h.ticker,
          companyName: h.companyName,
          quantity: h.quantity,
          avgBuyPrice: h.avgBuyPrice,
          livePrice,
          invested: +invested.toFixed(2),
          currentValue: currentValue ? +currentValue.toFixed(2) : null,
          pnl,
          pnlPercent
        };
      })
    );

    res.json({
      holdings: enriched,
      totalInvested: +totalInvested.toFixed(2),
      totalCurrentValue: +totalCurrentValue.toFixed(2),
      totalPnL: +(totalCurrentValue - totalInvested).toFixed(2)
    });
  } catch (error) {
    res.status(500).json({ message: error.message });
  }
};

// POST /api/portfolio/add
const addHolding = async (req, res) => {
  const { ticker, quantity, avgBuyPrice, companyName } = req.body;

  if (!ticker || !quantity || !avgBuyPrice) {
    return res.status(400).json({ message: 'ticker, quantity, and avgBuyPrice are required' });
  }

  try {
    let portfolio = await Portfolio.findOne({ user: req.user._id });

    if (!portfolio) {
      portfolio = await Portfolio.create({
        user: req.user._id,
        holdings: []
      });
    }

    const existing = portfolio.holdings.find(
      h => h.ticker === ticker.toUpperCase()
    );

    if (existing) {
      const totalQty = existing.quantity + quantity;
      existing.avgBuyPrice = +((existing.quantity * existing.avgBuyPrice + quantity * avgBuyPrice) / totalQty).toFixed(2);
      existing.quantity = totalQty;
    } else {
      portfolio.holdings.push({
        ticker: ticker.toUpperCase(),
        companyName: companyName || 'N/A',
        quantity,
        avgBuyPrice
      });
    }

    await portfolio.save();

const holding = portfolio.holdings.find(
  h => h.ticker === ticker.toUpperCase()
);

res.status(201).json({
  success: true,
  message: "Holding added successfully",
  holding: {
    ticker: holding.ticker,
    companyName: holding.companyName,
    quantity: holding.quantity,
    avgBuyPrice: holding.avgBuyPrice
  }
});
  } catch (error) {
    res.status(500).json({ message: error.message });
  }
};

// PUT /api/portfolio/:ticker
const updateHolding = async (req, res) => {
  const { ticker } = req.params;
  const { quantity, avgBuyPrice } = req.body;

  try {
    const portfolio = await Portfolio.findOne({
      user: req.user._id,
    });

    if (!portfolio) {
      return res.status(404).json({
        success: false,
        message: "Portfolio not found",
      });
    }

    const holding = portfolio.holdings.find(
      (h) => h.ticker === ticker.toUpperCase()
    );

    if (!holding) {
      return res.status(404).json({
        success: false,
        message: "Holding not found",
      });
    }

    if (quantity !== undefined)
      holding.quantity = quantity;

    if (avgBuyPrice !== undefined)
      holding.avgBuyPrice = avgBuyPrice;

    await portfolio.save();

    res.json({
      success: true,
      message: "Holding updated successfully",
      holding: {
        ticker: holding.ticker,
        companyName: holding.companyName,
        quantity: holding.quantity,
        avgBuyPrice: holding.avgBuyPrice,
      },
    });
  } catch (error) {
    res.status(500).json({
      success: false,
      message: error.message,
    });
  }
};

// DELETE /api/portfolio/:ticker
const removeHolding = async (req, res) => {
  const { ticker } = req.params;

  try {
    const portfolio = await Portfolio.findOne({ user: req.user._id });
    if (!portfolio) return res.status(404).json({ message: 'Portfolio not found' });

    portfolio.holdings = portfolio.holdings.filter(
      h => h.ticker !== ticker.toUpperCase()
    );

    await portfolio.save();
    res.json({ 
        success:true,
        message: `${ticker.toUpperCase()} removed from portfolio` });
  } catch (error) {
    res.status(500).json({ message: error.message });
  }
};

module.exports = { getPortfolio, addHolding, updateHolding, removeHolding };