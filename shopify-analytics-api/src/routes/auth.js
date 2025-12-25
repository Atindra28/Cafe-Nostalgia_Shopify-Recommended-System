const express = require('express');
const router = express.Router();
const crypto = require('crypto');
const axios = require('axios');
const Store = require('../models/Store');

const SHOPIFY_API_KEY = process.env.SHOPIFY_API_KEY;
const SHOPIFY_API_SECRET = process.env.SHOPIFY_API_SECRET;
const SHOPIFY_SCOPES = process.env.SHOPIFY_SCOPES || 'read_products,read_orders,read_customers,read_inventory';
const APP_URL = process.env.APP_URL || 'http://localhost:3000';


router.get('/shopify', (req, res) => {
    const { shop } = req.query;

    if (!shop) {
        return res.status(400).json({
            error: {
                message: 'Missing shop parameter. Usage: /api/v1/auth/shopify?shop=your-store.myshopify.com',
                status: 400
            }
        });
    }

    const shopRegex = /^[a-zA-Z0-9][a-zA-Z0-9\-]*\.myshopify\.com$/;
    if (!shopRegex.test(shop)) {
        return res.status(400).json({
            error: {
                message: 'Invalid shop domain format. Must be: your-store.myshopify.com',
                status: 400
            }
        });
    }

    const state = crypto.randomBytes(16).toString('hex');
    const redirectUri = `${APP_URL}/api/v1/auth/callback`;

    const authUrl = `https://${shop}/admin/oauth/authorize?` +
        `client_id=${SHOPIFY_API_KEY}&` +
        `scope=${SHOPIFY_SCOPES}&` +
        `redirect_uri=${encodeURIComponent(redirectUri)}&` +
        `state=${state}`;

    console.log(`🔐 Initiating OAuth for shop: ${shop}`);


    res.redirect(authUrl);
});


router.get('/callback', async (req, res) => {
    const { code, shop, state } = req.query;

    if (!code || !shop) {
        return res.status(400).json({
            error: {
                message: 'Missing required parameters from Shopify callback',
                status: 400
            }
        });
    }

    try {
        console.log(`🔄 Processing OAuth callback for shop: ${shop}`);

        const accessTokenUrl = `https://${shop}/admin/oauth/access_token`;
        const tokenResponse = await axios.post(accessTokenUrl, {
            client_id: SHOPIFY_API_KEY,
            client_secret: SHOPIFY_API_SECRET,
            code: code
        });

        const { access_token, scope } = tokenResponse.data;

        await Store.upsert(shop, access_token, scope);

        console.log(`✅ OAuth successful for shop: ${shop}`);
        console.log(`   Granted scopes: ${scope}`);

        res.json({
            success: true,
            message: 'Successfully authenticated with Shopify',
            shop: shop,
            scopes: scope.split(','),
            next_steps: 'You can now ask questions using POST /api/v1/questions'
        });

    } catch (error) {
        console.error('OAuth error:', error.response?.data || error.message);

        res.status(500).json({
            error: {
                message: 'Failed to complete OAuth flow',
                details: error.response?.data || error.message,
                status: 500
            }
        });
    }
});


router.post('/manual', async (req, res) => {
    const { shop, access_token } = req.body;

    if (!shop || !access_token) {
        return res.status(400).json({
            error: {
                message: 'Both shop and access_token are required',
                status: 400
            }
        });
    }

    try {
        await Store.upsert(shop, access_token, 'manually_added');

        console.log(`✅ Manually added credentials for shop: ${shop}`);

        res.json({
            success: true,
            message: 'Store credentials saved successfully',
            shop: shop
        });
    } catch (error) {
        console.error('Error saving credentials:', error);
        res.status(500).json({
            error: {
                message: 'Failed to save credentials',
                status: 500
            }
        });
    }
});


router.get('/stores', async (req, res) => {
    try {
        const stores = await Store.findAll();
        res.json({
            count: stores.length,
            stores: stores.map(s => ({
                shop_name: s.shop_name,
                scope: s.scope,
                authenticated_at: s.created_at
            }))
        });
    } catch (error) {
        console.error('Error fetching stores:', error);
        res.status(500).json({
            error: {
                message: 'Failed to fetch stores',
                status: 500
            }
        });
    }
});

module.exports = router;
