"""
Main Agentic Workflow for processing natural language questions
"""
from typing import Dict, Any
import json
from datetime import datetime

from app.services.llm_service import LLMService
from app.services.shopify_client import ShopifyClient
from app.utils.prompts import (
    INTENT_CLASSIFICATION_PROMPT,
    SHOPIFYQL_GENERATION_PROMPT,
    RESULT_EXPLANATION_PROMPT,
    AMBIGUOUS_QUESTION_PROMPT
)


class QuestionAgent:
    """
    Agentic workflow for processing Shopify analytics questions
    
    Workflow Steps:
    1. Intent Understanding - Classify the question type
    2. Planning - Determine data requirements
    3. Query Generation - Create Shopify API strategy
    4. Execution - Fetch data from Shopify
    5. Analysis - Process and aggregate data
    6. Explanation - Convert to business-friendly insights
    """
    
    def __init__(self):
        self.llm = LLMService()
        print("🤖 Question Agent initialized")
    
    async def process_question(
        self,
        shop_name: str,
        access_token: str,
        question: str
    ) -> Dict[str, Any]:
        """
        Main entry point for processing a question
        
        Args:
            shop_name: Shopify store name
            access_token: Shopify access token
            question: Natural language question
            
        Returns:
            Dictionary with answer, confidence, and metadata
        """
        print(f"\n🔍 STEP 1: Understanding Intent")
        print(f"   Question: {question}")
        
        # Step 1: Classify intent
        intent_result = await self._classify_intent(question)
        print(f"   Intent: {intent_result['intent']}")
        print(f"   Confidence: {intent_result['confidence']}")
        print(f"   Time Period: {intent_result.get('time_period', 'N/A')}")
        
        if intent_result['confidence'] == 'low':
            print(f"\n⚠️  Question is too ambiguous")
            return await self._handle_ambiguous_question(question)
        
        print(f"\n📋 STEP 2: Planning Data Fetch")
        query_plan = await self._generate_query_plan(question, intent_result)
        print(f"   Data Source: {query_plan['data_source']}")
        print(f"   Method: {query_plan['method']}")
        
        print(f"\n🔄 STEP 3: Fetching Data from Shopify")
        shopify_client = ShopifyClient(shop_name, access_token)
        raw_data = await self._execute_query(shopify_client, query_plan)
        print(f"   Retrieved {len(raw_data) if isinstance(raw_data, list) else 1} records")
        
        print(f"\n📊 STEP 4: Analyzing Data")
        analysis_results = await self._analyze_data(raw_data, query_plan, intent_result)
        
        print(f"\n💡 STEP 5: Generating Insights")
        explanation = await self._explain_results(
            question,
            raw_data,
            analysis_results,
            intent_result
        )
        
        return {
            "answer": explanation['answer'],
            "confidence": explanation['confidence'],
            "query_used": query_plan.get('reasoning', 'Shopify Admin API'),
            "data_source": query_plan['data_source'],
            "reasoning": f"Intent: {intent_result['intent']}, Method: {query_plan['method']}"
        }
    
    async def _classify_intent(self, question: str) -> Dict[str, Any]:
        """Step 1: Classify user intent"""
        prompt = INTENT_CLASSIFICATION_PROMPT.format(question=question)
        
        try:
            result = await self.llm.generate_json(prompt)
            return result
        except Exception as e:
            print(f"   ⚠️  Intent classification failed: {e}")
            return {
                "intent": "sales",
                "confidence": "low",
                "time_period": "last_30_days",
                "entities": {},
                "reasoning": "Fallback classification due to error"
            }
    
    async def _generate_query_plan(
        self,
        question: str,
        intent_result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Step 2: Generate data fetching strategy"""
        prompt = SHOPIFYQL_GENERATION_PROMPT.format(
            question=question,
            intent=intent_result['intent'],
            time_period=intent_result.get('time_period', 'null'),
            entities=json.dumps(intent_result.get('entities', {}))
        )
        
        try:
            result = await self.llm.generate_json(prompt)
            return result
        except Exception as e:
            print(f"   ⚠️  Query planning failed: {e}")
            return {
                "data_source": "orders",
                "method": "get_orders_in_date_range",
                "parameters": {"days_back": 30},
                "filters": {},
                "aggregation": {"type": "count"},
                "reasoning": "Fallback query due to error"
            }
    
    async def _execute_query(
        self,
        shopify_client: ShopifyClient,
        query_plan: Dict[str, Any]
    ) -> Any:
        """Step 3: Execute query against Shopify API"""
        method_name = query_plan['method']
        parameters = query_plan.get('parameters', {})
        
        if hasattr(shopify_client, method_name):
            method = getattr(shopify_client, method_name)
            try:
                return await method(**parameters)
            except Exception as e:
                print(f"   ⚠️  Shopify API call failed: {e}")
                return []
        else:
            print(f"   ⚠️  Unknown method: {method_name}")
            return []
    
    async def _analyze_data(
        self,
        raw_data: Any,
        query_plan: Dict[str, Any],
        intent_result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Step 4: Analyze and aggregate the raw data"""
        if not raw_data or (isinstance(raw_data, list) and len(raw_data) == 0):
            return {
                "summary": "No data found",
                "count": 0,
                "details": []
            }
        
        aggregation = query_plan.get('aggregation', {})
        agg_type = aggregation.get('type')
        
        if agg_type == 'top_n':
            return self._aggregate_top_n(raw_data, aggregation)
        elif agg_type == 'sum':
            return self._aggregate_sum(raw_data, aggregation)
        elif agg_type == 'count':
            return self._aggregate_count(raw_data, aggregation)
        elif agg_type == 'average':
            return self._aggregate_average(raw_data, aggregation)
        else:
            return {
                "summary": f"Retrieved {len(raw_data) if isinstance(raw_data, list) else 1} records",
                "count": len(raw_data) if isinstance(raw_data, list) else 1,
                "sample": raw_data[:3] if isinstance(raw_data, list) else raw_data
            }
    
    def _aggregate_top_n(self, data: list, aggregation: Dict) -> Dict:
        """Aggregate top N items"""
        if not data:
            return {"summary": "No data", "top_items": []}
        
        limit = aggregation.get('limit', 5)
        group_by = aggregation.get('group_by', 'product')
        
        if group_by == 'product':
            product_sales = {}
            for order in data:
                line_items = order.get('line_items', [])
                for item in line_items:
                    product_name = item.get('name', 'Unknown')
                    quantity = item.get('quantity', 0)
                    product_sales[product_name] = product_sales.get(product_name, 0) + quantity
            
            sorted_products = sorted(product_sales.items(), key=lambda x: x[1], reverse=True)[:limit]
            
            return {
                "summary": f"Top {limit} products by sales volume",
                "top_items": [{"name": name, "quantity": qty} for name, qty in sorted_products],
                "total_products": len(product_sales)
            }
        
        return {"summary": "Aggregation completed", "count": len(data)}
    
    def _aggregate_sum(self, data: list, aggregation: Dict) -> Dict:
        """Sum aggregation"""
        field = aggregation.get('field', 'quantity')
        total = 0
        
        for item in data:
            if field in item:
                total += float(item.get(field, 0))
        
        return {
            "summary": f"Total {field}: {total}",
            "total": total,
            "count": len(data)
        }
    
    def _aggregate_count(self, data: list, aggregation: Dict) -> Dict:
        """Count aggregation"""
        return {
            "summary": f"Total count: {len(data)}",
            "count": len(data)
        }
    
    def _aggregate_average(self, data: list, aggregation: Dict) -> Dict:
        """Average aggregation"""
        field = aggregation.get('field', 'total_price')
        total = 0
        count = 0
        
        for item in data:
            if field in item:
                total += float(item.get(field, 0))
                count += 1
        
        average = total / count if count > 0 else 0
        
        return {
            "summary": f"Average {field}: {average:.2f}",
            "average": average,
            "count": count
        }
    
    async def _explain_results(
        self,
        question: str,
        raw_data: Any,
        analysis_results: Dict[str, Any],
        intent_result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Step 5: Convert results to business-friendly explanation"""
        
        data_summary = f"Retrieved {analysis_results.get('count', 0)} records. {analysis_results.get('summary', '')}"
        
        prompt = RESULT_EXPLANATION_PROMPT.format(
            question=question,
            data_summary=data_summary,
            analysis_results=json.dumps(analysis_results, indent=2)
        )
        
        try:
            result = await self.llm.generate_json(prompt)
            return result
        except Exception as e:
            print(f"   ⚠️  Result explanation failed: {e}")
            return {
                "answer": f"Based on the data, {analysis_results.get('summary', 'analysis completed')}.",
                "confidence": "medium",
                "key_insights": [],
                "recommendations": []
            }
    
    async def _handle_ambiguous_question(self, question: str) -> Dict[str, Any]:
        """Handle questions that are too vague"""
        prompt = AMBIGUOUS_QUESTION_PROMPT.format(question=question)
        
        try:
            result = await self.llm.generate_json(prompt)
            return {
                "answer": result['answer'],
                "confidence": "low",
                "query_used": "N/A - Question too ambiguous",
                "data_source": "none",
                "reasoning": "Question requires clarification"
            }
        except Exception:
            return {
                "answer": "I need more specific information to answer your question. Could you please provide more details about what you'd like to know?",
                "confidence": "low",
                "query_used": "N/A",
                "data_source": "none",
                "reasoning": "Question too ambiguous"
            }
