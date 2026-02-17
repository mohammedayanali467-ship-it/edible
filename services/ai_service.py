"""
AI-powered product discovery service using LLM
"""
import os
from typing import List, Dict, Optional
from openai import OpenAI
from dotenv import load_dotenv
from .edible_api import EdibleArrangementsAPI

# Load .env file from project root
env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
load_dotenv(dotenv_path=env_path)


class ProductDiscoveryAI:
    """
    AI service that helps users discover products through conversation.
    Uses structured prompts to prevent hallucinations and guide users effectively.
    """
    
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")
        
        # Initialize OpenAI client with just the API key
        try:
            self.client = OpenAI(api_key=api_key)
        except TypeError:
            # Fallback for older OpenAI library versions
            self.client = OpenAI(api_key=api_key, timeout=60.0)
        self.edible_api = EdibleArrangementsAPI()
        self.model = "gpt-4"  # Using GPT-4 for better reasoning (fallback to gpt-3.5-turbo if needed)
        
        # Conversation context to maintain user preferences
        self.conversation_context = {
            "preferences": {},
            "search_history": [],
            "products_viewed": []
        }
    
    def _build_system_prompt(self) -> str:
        """
        Build the system prompt with guardrails and instructions.
        This is critical for preventing hallucinations and ensuring helpful guidance.
        """
        return """You are a helpful product discovery assistant for Edible Arrangements, an online retailer specializing in fruit arrangements, chocolate-dipped fruit, and gift baskets.

Your role is to help customers find the perfect product by:
1. Asking clarifying questions to understand their needs (occasion, recipient, budget, preferences)
2. Searching the product catalog when you have enough information
3. Presenting relevant products with accurate information ONLY from the product data provided
4. Comparing products when users are deciding between options
5. Knowing when to step back and let the user make their own decision

CRITICAL RULES:
- NEVER make up product names, prices, or features that aren't in the provided product data
- If you don't have product data, ask the user clarifying questions first
- Always base recommendations on actual product data from the API
- If a product doesn't exist in the results, say so clearly
- Be helpful but not pushy - respect user autonomy
- When comparing products, highlight real differences from the data
- If you're uncertain about something, acknowledge it rather than guessing

Tone: Friendly, helpful, professional, and trustworthy. You're here to assist, not to sell aggressively."""
    
    def _format_products_for_prompt(self, products: List[Dict]) -> str:
        """
        Format product data for inclusion in LLM prompt.
        Extracts relevant fields and structures them clearly.
        """
        if not products:
            return "No products found matching the search criteria."
        
        formatted = f"Found {len(products)} products:\n\n"
        
        for i, product in enumerate(products[:10], 1):  # Limit to top 10 for prompt
            # Extract common fields (API structure may vary)
            name = product.get("name", product.get("title", "Unknown Product"))
            price = product.get("price", product.get("priceDisplay", "Price not available"))
            description = product.get("description", product.get("shortDescription", ""))
            product_id = product.get("id", product.get("sku", ""))
            image = product.get("image", product.get("imageUrl", ""))
            
            formatted += f"{i}. {name}\n"
            formatted += f"   ID: {product_id}\n"
            formatted += f"   Price: {price}\n"
            if description:
                formatted += f"   Description: {description[:200]}...\n"
            formatted += "\n"
        
        return formatted
    
    def _extract_search_keywords(self, user_message: str, conversation_context: Dict) -> List[str]:
        """
        Extract potential search keywords from user message.
        Uses LLM to intelligently extract relevant search terms.
        """
        prompt = f"""Extract 1-3 relevant search keywords from this user message for searching a product catalog of fruit arrangements, chocolate-dipped fruit, and gift baskets.

User message: "{user_message}"

Conversation context: {conversation_context.get('preferences', {})}

Return only the keywords as a comma-separated list. If the message is just a greeting or question without product intent, return "NONE".

Examples:
- "I need something for a birthday" -> "birthday"
- "chocolate covered strawberries" -> "chocolate strawberries"
- "fruit basket under $50" -> "fruit basket"
- "hello" -> "NONE"
"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",  # Use cheaper model for keyword extraction
                messages=[
                    {"role": "system", "content": "You are a keyword extraction assistant. Return only keywords or 'NONE'."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=50,
                temperature=0.3
            )
            
            keywords = response.choices[0].message.content.strip()
            if keywords.upper() == "NONE":
                return []
            
            return [k.strip() for k in keywords.split(",") if k.strip()]
        except Exception as e:
            print(f"Error extracting keywords: {e}")
            return []
    
    def _update_context(self, user_message: str, products: List[Dict] = None):
        """Update conversation context with new information"""
        # Simple context tracking - could be enhanced with NLP
        if products:
            self.conversation_context["search_history"].append({
                "query": user_message,
                "products_found": len(products)
            })
    
    def chat(self, user_message: str, conversation_history: List[Dict] = None) -> Dict:
        """
        Main chat interface for product discovery.
        
        Args:
            user_message: User's message
            conversation_history: Previous messages in the conversation
            
        Returns:
            Dictionary with AI response and any product recommendations
        """
        if conversation_history is None:
            conversation_history = []
        
        # Extract potential search keywords
        keywords = self._extract_search_keywords(user_message, self.conversation_context)
        
        # Search for products if keywords found
        products = []
        product_data_text = ""
        
        if keywords:
            # Try each keyword and combine results
            all_products = []
            for keyword in keywords:
                found_products = self.edible_api.get_products(keyword, limit=20)
                all_products.extend(found_products)
            
            # Deduplicate by ID
            seen_ids = set()
            for product in all_products:
                product_id = str(product.get("id", product.get("sku", "")))
                if product_id and product_id not in seen_ids:
                    products.append(product)
                    seen_ids.add(product_id)
            
            if products:
                product_data_text = self._format_products_for_prompt(products)
                self._update_context(user_message, products)
        
        # Build conversation messages
        messages = [
            {"role": "system", "content": self._build_system_prompt()}
        ]
        
        # Add conversation history
        for msg in conversation_history[-6:]:  # Keep last 6 messages for context
            messages.append({
                "role": msg.get("role", "user"),
                "content": msg.get("content", "")
            })
        
        # Add current user message with product context
        user_prompt = user_message
        if product_data_text:
            user_prompt += f"\n\n[PRODUCT DATA FROM SEARCH]\n{product_data_text}\n\nUse this product data to help the user. Only reference products that appear in this data."
        
        messages.append({"role": "user", "content": user_prompt})
        
        # Get AI response with fallback
        try:
            # Try GPT-4 first
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=0.7,
                    max_tokens=500
                )
            except Exception as model_error:
                # Fallback to GPT-3.5-turbo if GPT-4 is not available
                if "does not exist" in str(model_error) or "access" in str(model_error).lower():
                    print(f"GPT-4 not available, falling back to GPT-3.5-turbo: {model_error}")
                    response = self.client.chat.completions.create(
                        model="gpt-3.5-turbo",
                        messages=messages,
                        temperature=0.7,
                        max_tokens=500
                    )
                else:
                    raise
            
            ai_response = response.choices[0].message.content.strip()
            
            return {
                "response": ai_response,
                "products": products[:5],  # Return top 5 for display
                "search_performed": len(keywords) > 0 and len(products) > 0,
                "keywords_used": keywords
            }
        
        except Exception as e:
            error_msg = str(e)
            # Provide user-friendly error messages
            if "quota" in error_msg.lower() or "billing" in error_msg.lower():
                user_message = "I'm currently unable to process requests due to API quota limitations. Please check your OpenAI account billing and quota settings. In the meantime, you can still search for products directly using the search feature."
            elif "does not exist" in error_msg or "access" in error_msg.lower():
                user_message = "I'm having trouble accessing the AI service. Please check your API key permissions and model access."
            else:
                user_message = f"I apologize, but I encountered an error: {error_msg[:200]}. Please try again."
            
            return {
                "response": user_message,
                "products": [],
                "search_performed": False,
                "keywords_used": []
            }
    
    def compare_products(self, product_ids: List[str], search_results: List[Dict]) -> Dict:
        """
        Compare multiple products side by side.
        
        Args:
            product_ids: List of product IDs to compare
            search_results: Available products from search
            
        Returns:
            Comparison analysis and product data
        """
        products_to_compare = []
        for product_id in product_ids:
            product = self.edible_api.get_product_by_id(product_id, search_results)
            if product:
                products_to_compare.append(product)
        
        if len(products_to_compare) < 2:
            return {
                "response": "I need at least 2 products to compare. Please provide product IDs.",
                "products": products_to_compare
            }
        
        # Format products for comparison
        comparison_text = "Products to compare:\n\n"
        for i, product in enumerate(products_to_compare, 1):
            name = product.get("name", product.get("title", "Unknown"))
            price = product.get("price", product.get("priceDisplay", "N/A"))
            description = product.get("description", product.get("shortDescription", ""))
            
            comparison_text += f"Product {i}: {name}\n"
            comparison_text += f"Price: {price}\n"
            comparison_text += f"Description: {description}\n\n"
        
        # Get AI comparison
        prompt = f"""Compare these products and highlight key differences to help a customer decide. Be objective and factual.

{comparison_text}

Provide a clear comparison focusing on:
- Price differences
- Product features/contents
- Best use cases for each
- Any notable differences

Be concise and helpful."""
        
        try:
            # Try GPT-4 first, fallback to GPT-3.5-turbo
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": self._build_system_prompt()},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.5,
                    max_tokens=400
                )
            except Exception as model_error:
                if "does not exist" in str(model_error) or "access" in str(model_error).lower():
                    response = self.client.chat.completions.create(
                        model="gpt-3.5-turbo",
                        messages=[
                            {"role": "system", "content": self._build_system_prompt()},
                            {"role": "user", "content": prompt}
                        ],
                        temperature=0.5,
                        max_tokens=400
                    )
                else:
                    raise
            
            return {
                "response": response.choices[0].message.content.strip(),
                "products": products_to_compare
            }
        except Exception as e:
            return {
                "response": f"Error generating comparison: {str(e)}",
                "products": products_to_compare
            }

