const mongoose = require('mongoose');

const newsSchema = new mongoose.Schema({
  ticker: {
    type: String,
    required: true,
    uppercase: true
  },
  headlines: [
    {
      title: String,
      description: String,
      url: String,
      publishedAt: String,
      source: String
    }
  ],
  cachedAt: {
    type: Date,
    default: Date.now
  }
}, { timestamps: true });

newsSchema.index({ cachedAt: 1 }, { expireAfterSeconds: 14400 });

module.exports = mongoose.model('News', newsSchema);