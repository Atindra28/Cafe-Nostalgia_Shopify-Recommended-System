@echo off
echo ========================================
echo Testing Shopify AI Analytics
echo ========================================
echo.

echo [1/3] Testing API Gateway Health...
curl -s http://localhost:3000/health
echo.
echo.

echo [2/3] Testing AI Service Health...
curl -s http://localhost:8000/health
echo.
echo.

echo [3/3] Adding test store credentials...
curl -X POST http://localhost:3000/api/v1/auth/manual ^
  -H "Content-Type: application/json" ^
  -d "{\"shop\": \"demo-store.myshopify.com\", \"access_token\": \"test_token_demo\"}"
echo.
echo.

echo [4/4] Asking a test question...
curl -X POST http://localhost:3000/api/v1/questions ^
  -H "Content-Type: application/json" ^
  -d "{\"store_id\": \"demo-store.myshopify.com\", \"question\": \"What were my top 5 selling products last week?\"}"
echo.
echo.

echo ========================================
echo Test Complete!
echo ========================================
echo.
echo If you see JSON responses above, everything is working!
echo Check the terminal windows for detailed logs.
echo.
pause
