// ======================================
// Recommendation Controller
// Calls Python AI service
// ======================================

const axios = require('axios');

const getIndicators = async (req, res) => {
  const { ticker } = req.params;

  try {
    const response = await axios.post(
      `${process.env.PYTHON_SERVICE_URL}/indicators`,
      { ticker: ticker.toUpperCase() }
    );

    res.json(response.data);
  } catch (error) {
    res.status(500).json({ message: error.message });
  }
};

module.exports = { getIndicators };