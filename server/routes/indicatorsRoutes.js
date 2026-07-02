const express = require('express');
const router = express.Router();
const { getIndicators } = require('../controllers/indicatorsController');
const { protect } = require('../middleware/authMiddleware');

router.get('/:ticker', protect, getIndicators);

module.exports = router;