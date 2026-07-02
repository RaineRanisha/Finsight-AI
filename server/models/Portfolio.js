const mongoose = require('mongoose');

const holdingSchema = new mongoose.Schema({
  ticker: {
    type: String,
    required: true,
    uppercase: true
  },
  companyName: {
    type: String,
    default: 'N/A'
  },
  quantity: {
    type: Number,
    required: true,
    min: 0
  },
  avgBuyPrice: {
    type: Number,
    required: true,
    min: 0
  }
});

const portfolioSchema = new mongoose.Schema({
  user: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User',
    required: true,
    unique: true
  },
  holdings: [holdingSchema]
}, { timestamps: true });

module.exports = mongoose.model('Portfolio', portfolioSchema);