const mongoose = require('mongoose');

const analysisHistorySchema = new mongoose.Schema(
  {
    user: {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'User',
      required: true
    },

    ticker: {
      type: String,
      required: true,
      uppercase: true
    },

    overallSentiment: String,

    aggregateScore: Number,

    positive: Number,

    negative: Number,

    neutral: Number,

    results: [
      {
        headline: String,
        label: String,
        score: Number
      }
    ]
  },
  { timestamps: true }
);

module.exports =
  mongoose.models.AnalysisHistory ||
  mongoose.model('AnalysisHistory', analysisHistorySchema);