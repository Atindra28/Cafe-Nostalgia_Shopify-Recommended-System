const axios = require('axios');

const AI_SERVICE_URL = process.env.AI_SERVICE_URL || 'http://localhost:8000';

class AIServiceClient {
    constructor() {
        this.baseURL = AI_SERVICE_URL;
        this.timeout = 30000; // 30 seconds timeout for AI processing
    }


    //  * @param {Object} params - Question parameters
    //  * @param {string} params.shopName - Shopify store name
    //  * @param {string} params.accessToken - Shopify access token
    //  * @param {string} params.question - Natural language question
    //  * @returns {Promise<Object>} AI response with answer and metadata

    async askQuestion({ shopName, accessToken, question }) {
        try {
            console.log(`🤖 Forwarding question to AI service at ${this.baseURL}`);

            const response = await axios.post(
                `${this.baseURL}/api/v1/ask`,
                {
                    shop_name: shopName,
                    access_token: accessToken,
                    question: question
                },
                {
                    timeout: this.timeout,
                    headers: {
                        'Content-Type': 'application/json'
                    }
                }
            );

            return response.data;

        } catch (error) {
            console.error('AI Service error:', error.message);

            if (error.code === 'ECONNREFUSED') {
                throw new Error(`AI service unavailable at ${this.baseURL}. Make sure the Python service is running.`);
            }

            if (error.response) {
                const errorMessage = error.response.data?.error?.message || error.response.data?.detail || 'AI service error';
                throw new Error(`AI service error: ${errorMessage}`);
            }

            if (error.code === 'ETIMEDOUT' || error.code === 'ECONNABORTED') {
                throw new Error('AI service request timed out. The question may be too complex.');
            }

            throw new Error(`Failed to communicate with AI service: ${error.message}`);
        }
    }


    async healthCheck() {
        try {
            const response = await axios.get(`${this.baseURL}/health`, {
                timeout: 5000
            });
            return response.status === 200;
        } catch (error) {
            return false;
        }
    }
}

module.exports = AIServiceClient;
