const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
const dotenv = require('dotenv');
const questionsRouter = require('./routes/questions');
const authRouter = require('./routes/auth');
const { initializeDatabase } = require('./database/db');

dotenv.config();

const app = express();
const PORT = process.env.PORT || 3000;

app.use(helmet());
app.use(cors());
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

app.use((req, res, next) => {
  console.log(`[${new Date().toISOString()}] ${req.method} ${req.path}`);
  next();
});

app.use('/api/v1/questions', questionsRouter);
app.use('/api/v1/auth', authRouter);

app.get('/health', (req, res) => {
  res.json({
    status: 'ok',
    service: 'Shopify Analytics API',
    timestamp: new Date().toISOString()
  });
});

app.get('/', (req, res) => {
  res.json({
    message: 'Shopify AI Analytics API',
    version: '1.0.0',
    endpoints: {
      health: '/health',
      questions: 'POST /api/v1/questions',
      auth: {
        initiate: 'GET /api/v1/auth/shopify',
        callback: 'GET /api/v1/auth/callback'
      }
    }
  });
});

app.use((err, req, res, next) => {
  console.error('Error:', err);
  res.status(err.status || 500).json({
    error: {
      message: err.message || 'Internal server error',
      status: err.status || 500
    }
  });
});

app.use((req, res) => {
  res.status(404).json({
    error: {
      message: 'Endpoint not found',
      status: 404
    }
  });
});

initializeDatabase()
  .then(() => {
    app.listen(PORT, () => {
      console.log(`\n🚀 Shopify Analytics API Server running on port ${PORT}`);
      console.log(`📍 Health check: http://localhost:${PORT}/health`);
      console.log(`📍 API Base: http://localhost:${PORT}/api/v1`);
      console.log(`\n⏳ Waiting for requests...\n`);
    });
  })
  .catch((err) => {
    console.error('Failed to initialize database:', err);
    process.exit(1);
  });

module.exports = app;
