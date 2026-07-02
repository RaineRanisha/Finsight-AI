const express = require("express");
const router = express.Router();

const controller = require("../controllers/stockFullController");


const { getFullAnalysis } = controller;

const { protect } = require("../middleware/authMiddleware");

router.get("/:ticker/full", protect, getFullAnalysis);

module.exports = router;