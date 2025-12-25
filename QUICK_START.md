# Quick Setup and Run Guide

This guide will help you get the Shopify AI Analytics application running in minutes.

## Prerequisites Check

Before starting, ensure you have:
- ✅ Node.js 18+ installed (`node --version`)
- ✅ Python 3.10+ installed (`python --version`)
- ✅ A Google Gemini API key (free at https://makersuite.google.com/app/apikey)

## Step-by-Step Setup

### Step 1: Install Node.js Dependencies

```bash
cd shopify-analytics-api
npm install
```

**Expected output:** `added 481 packages` (takes ~30 seconds)

### Step 2: Configure Node.js API

Edit `shopify-analytics-api/.env` and set:
```env
GEMINI_API_KEY=your_actual_api_key_here
```

All other defaults are fine for testing.

### Step 3: Install Python Dependencies

```bash
cd ..\ai-service

# Create virtual environment
python -m venv venv

# Activate it
venv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

**Expected output:** Successfully installed fastapi, uvicorn, etc.

### Step 4: Configure Python AI Service

Edit `ai-service/.env` and set:
```env
GEMINI_API_KEY=your_actual_api_key_here
```

### Step 5: Start Both Services

**Terminal 1 - Python AI Service:**
```bash
cd ai-service
venv\Scripts\activate
python -m uvicorn app.main:app --reload --port 8000
```

Wait for: `✅ Initialized Gemini LLM (gemini-pro)`

**Terminal 2 - Node.js API:**
```bash
cd shopify-analytics-api
npm run dev
```

Wait for: `🚀 Shopify Analytics API Server running on port 3000`

## Quick Test

### Test 1: Health Checks

```powershell
# Test API Gateway
Invoke-RestMethod http://localhost:3000/health

# Test AI Service
Invoke-RestMethod http://localhost:8000/health
```

### Test 2: Add Test Store

```powershell
$creds = @{
    shop = "demo-store.myshopify.com"
    access_token = "test_token_demo"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:3000/api/v1/auth/manual" `
  -Method Post `
  -ContentType "application/json" `
  -Body $creds
```

### Test 3: Ask a Question

```powershell
$question = @{
    store_id = "demo-store.myshopify.com"
    question = "What were my top 5 selling products last week?"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:3000/api/v1/questions" `
  -Method Post `
  -ContentType "application/json" `
  -Body $question
```

**Expected:** You'll get an AI-generated response explaining that no data is available (since it's a test store), but the full workflow will execute successfully!

## Common Issues

### Issue: Python not found
**Solution:** Install Python from python.org or Microsoft Store

### Issue: `pip` not recognized
**Solution:** Use `python -m pip install -r requirements.txt` instead

### Issue: Port already in use
**Solution:** Change PORT in `.env` files to different ports (e.g., 3001, 8001)

### Issue: GEMINI_API_KEY error
**Solution:** Make sure you've edited `.env` (not `.env.example`) and added your actual API key

## Next Steps

1. **Get a real Shopify store**: Create a development store at partners.shopify.com
2. **Set up OAuth**: Add Shopify app credentials to `.env`
3. **Test with real data**: Complete OAuth flow and ask real questions
4. **Explore examples**: Check `API_EXAMPLES.md` for more question types

## File Locations

- Node.js API: `c:\Users\HP\Desktop\cafe nostalgia intershala\shopify-analytics-api`
- Python AI Service: `c:\Users\HP\Desktop\cafe nostalgia intershala\ai-service`
- Documentation: `c:\Users\HP\Desktop\cafe nostalgia intershala\README.md`

---

**Need help?** Check the full README.md for detailed documentation.
