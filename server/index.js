const {
  notFound,
  errorHandler,
} = require("./middleware/errorMiddleware");
const express = require('express');
const cors = require('cors');
const dotenv = require('dotenv');
const connectDB = require('./config/db');


dotenv.config();
connectDB();

const app = express();

app.use(cors());
app.use(express.json());

app.use('/api/auth', require('./routes/authRoutes'));
app.use('/api/stock', require('./routes/stockRoutes'));
app.use('/api/stock', require('./routes/stockFullRoutes'));

app.use('/api/news', require('./routes/newsRoutes'));
app.use('/api/analysis', require('./routes/analysisRoutes'));
app.use('/api/indicators', require('./routes/indicatorsRoutes'));
app.use('/api/recommend', require('./routes/recommendationRoutes'));
app.use("/api/portfolio", require("./routes/portfolioRoutes"));

app.get('/', (req, res) => res.send('FinSight API running'));

app.use(notFound);
app.use(errorHandler);

const PORT = process.env.PORT || 5000;
app.listen(PORT, () => console.log(`Server running on port ${PORT}`));