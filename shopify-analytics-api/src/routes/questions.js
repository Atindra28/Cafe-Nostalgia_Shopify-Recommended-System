const express = require('express');
const router = express.Router();
const { body, validationResult } = require('express-validator');
const Store = require('../models/Store');
const QuestionLog = require('../models/QuestionLog');
const AIServiceClient = require('../services/AIServiceClient');


router.post(
    '/',
    [
        body('store_id').notEmpty().withMessage('store_id is required'),
        body('question').notEmpty().withMessage('question is required').isLength({ min: 5 }).withMessage('question must be at least 5 characters')
    ],
    async (req, res) => {
        const errors = validationResult(req);
        if (!errors.isEmpty()) {
            return res.status(400).json({
                error: {
                    message: 'Validation failed',
                    details: errors.array()
                }
            });
        }

        const { store_id, question } = req.body;
        const startTime = Date.now();

        try {
            const store = await Store.findByShopName(store_id);

            if (!store) {
                return res.status(404).json({
                    error: {
                        message: `Store '${store_id}' not found. Please authenticate first using /api/v1/auth/shopify`,
                        status: 404
                    }
                });
            }

            console.log(`📝 Processing question for store: ${store_id}`);
            console.log(`   Question: "${question}"`);

            const aiClient = new AIServiceClient();
            const aiResponse = await aiClient.askQuestion({
                shopName: store_id,
                accessToken: store.access_token,
                question: question
            });

            const responseTime = Date.now() - startTime;

            try {
                await QuestionLog.create({
                    shopName: store_id,
                    question: question,
                    answer: aiResponse.answer,
                    confidence: aiResponse.confidence,
                    queryUsed: aiResponse.query_used,
                    dataSource: aiResponse.data_source,
                    responseTimeMs: responseTime
                });
            } catch (logErr) {
                console.error('Failed to log question:', logErr);
            }

            console.log(`✅ Response generated in ${responseTime}ms`);

            res.json({
                answer: aiResponse.answer,
                confidence: aiResponse.confidence,
                metadata: {
                    query_used: aiResponse.query_used,
                    data_source: aiResponse.data_source,
                    response_time_ms: responseTime
                }
            });

        } catch (error) {
            console.error('Error processing question:', error);

            if (error.message.includes('AI service unavailable')) {
                return res.status(503).json({
                    error: {
                        message: 'AI service is currently unavailable. Please try again later.',
                        status: 503
                    }
                });
            }

            if (error.message.includes('Shopify API')) {
                return res.status(502).json({
                    error: {
                        message: 'Failed to fetch data from Shopify. Please check your store credentials.',
                        status: 502
                    }
                });
            }

            res.status(500).json({
                error: {
                    message: error.message || 'Failed to process question',
                    status: 500
                }
            });
        }
    }
);


router.get('/history/:store_id', async (req, res) => {
    const { store_id } = req.params;
    const limit = parseInt(req.query.limit) || 10;

    try {
        const history = await QuestionLog.findByShopName(store_id, limit);
        res.json({
            store_id,
            count: history.length,
            history: history.map(log => ({
                question: log.question,
                answer: log.answer,
                confidence: log.confidence,
                timestamp: log.created_at
            }))
        });
    } catch (error) {
        console.error('Error fetching history:', error);
        res.status(500).json({
            error: {
                message: 'Failed to fetch question history',
                status: 500
            }
        });
    }
});

module.exports = router;
