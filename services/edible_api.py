"""
Service for integrating with Edible Arrangements search API
"""
import requests
import json
from typing import List, Dict, Optional


class EdibleArrangementsAPI:
    """Client for Edible Arrangements product search API"""
    
    BASE_URL = "https://www.ediblearrangements.com/api/search/"
    
    def __init__(self):
        self.headers = {
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
    
    def search(self, keyword: str) -> Dict:
        """
        Search for products using a keyword
        
        Args:
            keyword: Search term
            
        Returns:
            Dictionary containing API response with products
        """
        payload = {"keyword": keyword}
        
        try:
            response = requests.post(
                self.BASE_URL,
                json=payload,
                headers=self.headers,
                timeout=10
            )
            response.raise_for_status()
            
            return response.json()
        except requests.exceptions.RequestException as e:
            return {
                "error": str(e),
                "products": [],
                "total": 0
            }
    
    def get_products(self, keyword: str, limit: int = 50) -> List[Dict]:
        """
        Get list of products matching keyword
        
        Args:
            keyword: Search term
            limit: Maximum number of products to return
            
        Returns:
            List of product dictionaries
        """
        result = self.search(keyword)
        
        if "error" in result:
            return []
        
        # Handle different possible response structures
        products = result.get("products", []) or result.get("data", []) or []
        
        # Limit results
        return products[:limit]
    
    def get_product_by_id(self, product_id: str, search_results: List[Dict]) -> Optional[Dict]:
        """
        Find a specific product by ID from search results
        
        Args:
            product_id: Product identifier
            search_results: List of products from search
            
        Returns:
            Product dictionary if found, None otherwise
        """
        for product in search_results:
            if str(product.get("id", "")) == str(product_id):
                return product
        return None

