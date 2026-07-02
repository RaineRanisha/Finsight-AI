const axios = require("axios");

const getRecommendation = async (ticker) => {

    

    const response = await axios.post(
        `${process.env.PYTHON_SERVICE_URL}/predict`,
        {
            ticker
        }
    );

   

    return response.data;
};

module.exports = {
    getRecommendation,
};