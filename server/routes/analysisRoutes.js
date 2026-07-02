const express = require("express");
const router = express.Router();

const { analyzeTicker } = require("../controllers/analysisController");
const { protect } = require("../middleware/authMiddleware");

router.get("/:ticker", protect, analyzeTicker);

module.exports = router;