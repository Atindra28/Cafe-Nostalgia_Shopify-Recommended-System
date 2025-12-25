"""
Shopify API Client for fetching store data
"""
import httpx
import os
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta


class ShopifyClient:
    """Client for interacting with Shopify Admin API"""
    
    def __init__(self, shop_name: str, access_token: str):
        self.shop_name = shop_name
        self.access_token = access_token
        self.api_version = os.getenv("SHOPIFY_API_VERSION", "2024-01")
        self.base_url = f"https://{shop_name}/admin/api/{self.api_version}"
        
        self.headers = {
            "X-Shopify-Access-Token": access_token,
            "Content-Type": "application/json"
        }
    
    async def _make_request(self, endpoint: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """Make HTTP request to Shopify API"""
        url = f"{self.base_url}/{endpoint}.json"
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(url, headers=self.headers, params=params, timeout=30.0)
                response.raise_for_status()
                return response.json()
        except httpx.HTTPStatusError as e:
            raise Exception(f"Shopify API error: {e.response.status_code} - {e.response.text}")
        except Exception as e:
            raise Exception(f"Failed to fetch from Shopify: {str(e)}")
    
    async def get_products(self, limit: int = 50) -> List[Dict]:
        """Fetch products from store"""
        print(f"   📦 Fetching products (limit: {limit})")
        data = await self._make_request("products", params={"limit": limit})
        return data.get("products", [])
    
    async def get_orders(self, limit: int = 50, status: str = "any") -> List[Dict]:
        """Fetch orders from store"""
        print(f"   📋 Fetching orders (limit: {limit}, status: {status})")
        data = await self._make_request("orders", params={"limit": limit, "status": status})
        return data.get("orders", [])
    
    async def get_customers(self, limit: int = 50) -> List[Dict]:
        """Fetch customers from store"""
        print(f"   👥 Fetching customers (limit: {limit})")
        data = await self._make_request("customers", params={"limit": limit})
        return data.get("customers", [])
    
    async def get_inventory_levels(self, limit: int = 50) -> List[Dict]:
        """Fetch inventory levels"""
        print(f"   📊 Fetching inventory levels (limit: {limit})")
        
        # First get locations
        locations_data = await self._make_request("locations", params={"limit": 5})
        locations = locations_data.get("locations", [])
        
        if not locations:
            return []
        
        # Get inventory for first location
        location_id = locations[0]["id"]
        data = await self._make_request(f"locations/{location_id}/inventory_levels", params={"limit": limit})
        return data.get("inventory_levels", [])
    
    async def get_product_by_id(self, product_id: int) -> Optional[Dict]:
        """Fetch a specific product by ID"""
        print(f"   🔍 Fetching product ID: {product_id}")
        try:
            data = await self._make_request(f"products/{product_id}")
            return data.get("product")
        except Exception:
            return None
    
    async def get_orders_in_date_range(self, days_back: int = 30) -> List[Dict]:
        """Fetch orders from the last N days"""
        print(f"   📅 Fetching orders from last {days_back} days")
        
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days_back)
        
        params = {
            "created_at_min": start_date.isoformat(),
            "created_at_max": end_date.isoformat(),
            "limit": 250,
            "status": "any"
        }
        
        data = await self._make_request("orders", params=params)
        return data.get("orders", [])
