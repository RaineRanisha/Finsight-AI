const express = require('express');
const router = express.Router();
const {
  getPortfolio,
  addHolding,
  updateHolding,
  removeHolding
} = require('../controllers/portfolioController');
const { protect } = require('../middleware/authMiddleware');

router.get('/', protect, getPortfolio);
router.post('/add', protect, addHolding);
router.put('/:ticker', protect, updateHolding);
router.delete('/:ticker', protect, removeHolding);

module.exports = router;