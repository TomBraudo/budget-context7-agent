#!/usr/bin/env python3
"""
Example client showing how other services can call the Budget Context7 Agent API
"""

import requests
from typing import Optional, Dict, List

class BudgetContext7Client:
    """Client for interacting with the Budget Context7 Agent API"""
    
    def __init__(self, base_url: str = "http://localhost:8001"):
        """
        Initialize the client
        
        Args:
            base_url: Base URL of the Budget Context7 Agent API
        """
        self.base_url = base_url.rstrip('/')
    
    def health_check(self) -> bool:
        """
        Check if the Budget Context7 Agent API is healthy
        
        Returns:
            bool: True if API is healthy, False otherwise
        """
        try:
            response = requests.get(f"{self.base_url}/health", timeout=5)
            return response.status_code == 200
        except Exception:
            return False
    
    def get_recommendations(self, query: str, timeout: int = 90) -> Optional[Dict]:
        """
        Get library recommendations
        
        Args:
            query: User's question about which library/framework to use
            timeout: Request timeout in seconds (default 90 for research calls)
            
        Returns:
            Dict with recommendations or None if failed
        """
        try:
            response = requests.post(
                f"{self.base_url}/recommend",
                json={"query": query},
                timeout=timeout
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error calling Budget Context7 Agent: {e}")
            return None
    
    def get_top_recommendation(self, query: str) -> Optional[Dict]:
        """
        Get just the top library recommendation
        
        Args:
            query: User's question
            
        Returns:
            Dict with the top recommendation or None
        """
        results = self.get_recommendations(query)
        if results and results.get("status") == "success":
            data = results.get("data", {})
            results_list = data.get("results", [])
            if results_list:
                return results_list[0]
        return None
    
    def get_all_recommendations(self, query: str) -> List[Dict]:
        """
        Get all library recommendations
        
        Args:
            query: User's question
            
        Returns:
            List of recommendation dictionaries
        """
        results = self.get_recommendations(query)
        if results and results.get("status") == "success":
            data = results.get("data", {})
            return data.get("results", [])
        return []
    
    def get_metadata(self, query: str) -> Optional[Dict]:
        """
        Get extracted metadata (language, use case) from query
        
        Args:
            query: User's question
            
        Returns:
            Dict with metadata or None
        """
        results = self.get_recommendations(query)
        if results and results.get("status") == "success":
            return results.get("metadata", {})
        return None


def main():
    """Example usage of the Budget Context7 Client"""
    
    # Initialize client
    client = BudgetContext7Client()
    
    # Check health
    print("Checking API health...")
    if not client.health_check():
        print("❌ Budget Context7 Agent API is not available!")
        print("Make sure it's running: docker-compose up -d")
        return
    
    print("✅ API is healthy\n")
    
    # Example 1: Get all recommendations
    print("=" * 70)
    print("Example 1: Get library recommendations for web scraping")
    print("=" * 70)
    
    query = "I need to scrape data from websites"
    print(f"Query: {query}\n")
    
    results = client.get_all_recommendations(query)
    metadata = client.get_metadata(query)
    
    if metadata:
        print(f"Detected Language: {metadata.get('language')}")
        print(f"Use Case: {metadata.get('use_case')}\n")
    
    if results:
        print(f"Found {len(results)} recommendations:\n")
        for result in results:
            print(f"#{result['rank']}: {result['title']}")
            print(f"   URL: {result['url']}")
            print(f"   {result['summary'][:100]}...")
            print()
    else:
        print("No results found")
    
    # Example 2: Get just the top recommendation
    print("\n" + "=" * 70)
    print("Example 2: Get top recommendation for real-time chat")
    print("=" * 70)
    
    query = "build a real-time chat application in JavaScript"
    print(f"Query: {query}\n")
    
    top_result = client.get_top_recommendation(query)
    
    if top_result:
        print(f"Top Recommendation: {top_result['title']}")
        print(f"URL: {top_result['url']}")
        print(f"Summary: {top_result['summary']}")
    else:
        print("No results found")
    
    # Example 3: Different language detection
    print("\n" + "=" * 70)
    print("Example 3: Language detection test")
    print("=" * 70)
    
    test_queries = [
        "machine learning framework",  # Should default to Python
        "web framework in Go",  # Should detect Go
        "React alternative for building UIs",  # Should detect JavaScript
    ]
    
    for query in test_queries:
        metadata = client.get_metadata(query)
        if metadata:
            print(f"Query: '{query}'")
            print(f"  → Language: {metadata.get('language')}")
            print()


if __name__ == "__main__":
    main()

