"""
Carefully crafted prompts for the AI agent
"""

# Intent Classification Prompt
INTENT_CLASSIFICATION_PROMPT = """You are an AI assistant that classifies user questions about Shopify store data.

Analyze the following question and classify it into one of these categories:
- inventory: Questions about stock levels, inventory projections, reorder needs
- sales: Questions about sales performance, top products, revenue trends
- customers: Questions about customer behavior, repeat customers, customer segments
- forecasting: Questions about future predictions, trends, projections

Question: "{question}"

Respond with a JSON object in this exact format:
{{
  "intent": "inventory|sales|customers|forecasting",
  "confidence": "low|medium|high",
  "time_period": "last_7_days|last_30_days|last_90_days|next_7_days|next_30_days|null",
  "entities": {{
    "product_name": "extracted product name or null",
    "metric": "units|revenue|customers|orders|null",
    "threshold": "number or null"
  }},
  "reasoning": "brief explanation of classification"
}}"""

# ShopifyQL Generation Prompt
SHOPIFYQL_GENERATION_PROMPT = """You are an expert in Shopify data analysis and ShopifyQL.

Based on the user's question and intent analysis, generate the appropriate data fetching strategy.

Question: "{question}"
Intent: {intent}
Time Period: {time_period}
Entities: {entities}

Shopify has these main data sources:
- Products: product information, variants, pricing
- Orders: order history, line items, totals
- Customers: customer information, order history
- Inventory: stock levels, locations

Generate a JSON response with this format:
{{
  "data_source": "products|orders|customers|inventory",
  "method": "get_products|get_orders|get_customers|get_inventory_levels|get_orders_in_date_range",
  "parameters": {{
    "limit": 50,
    "days_back": 30,
    "status": "any"
  }},
  "filters": {{
    "product_name": "name to filter by or null",
    "min_quantity": "number or null"
  }},
  "aggregation": {{
    "type": "sum|count|average|top_n|null",
    "field": "quantity|total_price|null",
    "group_by": "product|customer|date|null",
    "limit": 5
  }},
  "reasoning": "explanation of data fetching strategy"
}}"""

# Result Explanation Prompt
RESULT_EXPLANATION_PROMPT = """You are a business analyst explaining Shopify data insights to a store owner.

Original Question: "{question}"
Data Retrieved: {data_summary}
Analysis Results: {analysis_results}

Your task:
1. Answer the question in simple, business-friendly language
2. Provide actionable insights
3. Use specific numbers and examples
4. Avoid technical jargon
5. Be concise but informative

Generate a JSON response:
{{
  "answer": "clear, business-friendly answer to the question",
  "confidence": "low|medium|high",
  "key_insights": [
    "insight 1",
    "insight 2"
  ],
  "recommendations": [
    "actionable recommendation 1",
    "actionable recommendation 2"
  ]
}}

If the data is insufficient or empty, explain what's missing and suggest next steps."""

# Ambiguous Question Handling Prompt
AMBIGUOUS_QUESTION_PROMPT = """The user asked: "{question}"

This question is too vague or ambiguous to answer directly. 

Generate a helpful response that:
1. Explains why the question needs clarification
2. Suggests 2-3 specific questions they could ask instead
3. Is friendly and helpful

Respond with JSON:
{{
  "answer": "friendly explanation and suggestions",
  "confidence": "low",
  "suggested_questions": [
    "specific question 1",
    "specific question 2",
    "specific question 3"
  ]
}}"""

# Mock Data Prompt (for testing without real Shopify data)
MOCK_DATA_GENERATION_PROMPT = """Generate realistic mock Shopify data for testing purposes.

Question: "{question}"
Intent: {intent}
Data Source: {data_source}

Create realistic sample data that would answer this question. Include:
- Realistic product names, prices, quantities
- Realistic dates and timestamps
- Varied but plausible values

Respond with JSON containing the mock data array."""
