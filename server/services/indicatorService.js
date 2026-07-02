const axios = require("axios");

const getIndicators = async (ticker) => {
  const response = await axios.post(
    `${process.env.PYTHON_SERVICE_URL}/indicators`,
    {
      ticker: ticker.toUpperCase(),
    }
  );

  return response.data;
};

module.exports = {
  getIndicators,
};