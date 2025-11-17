#!/usr/bin/env python3
"""
Simple test script for the Budget Context7 Agent API
Run this after starting the Docker container to verify the API is working
"""

import requests
import json
import sys

API_URL = "http://localhost:8001"

def test_health():
    """Test the health endpoint"""
    print("🏥 Testing health endpoint...")
    try:
        response = requests.get(f"{API_URL}/health")
        response.raise_for_status()
        print(f"✅ Health check passed: {response.json()}")
        return True
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def test_recommend(query: str):
    """Test the library recommendation endpoint"""
    print(f"\n🎯 Testing recommendation endpoint with query: '{query}'")
    try:
        response = requests.post(
            f"{API_URL}/recommend",
            json={"query": query},
            timeout=90  # Recommendations can take a while (calls research agent)
        )
        response.raise_for_status()
        
        data = response.json()
        print("✅ Recommendation completed successfully!")
        print("\n📊 Results:")
        print(json.dumps(data, indent=2))
        
        return True
    except requests.exceptions.Timeout:
        print("❌ Request timed out (research agent may be slow on first request)")
        return False
    except Exception as e:
        print(f"❌ Recommendation failed: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Response: {e.response.text}")
        return False

def main():
    print("=" * 70)
    print("Budget Context7 Agent API Test")
    print("=" * 70)
    
    # Test health endpoint
    if not test_health():
        print("\n❌ API is not running. Please start the Docker container:")
        print("   docker-compose up -d")
        sys.exit(1)
    
    # Test recommend endpoint
    test_queries = [
        "I need to build a REST API with authentication",
        "web scraping library for Python",
        "real-time data visualization in JavaScript"
    ]
    
    if len(sys.argv) > 1:
        test_queries = [" ".join(sys.argv[1:])]
    
    for query in test_queries:
        test_recommend(query)
        print()
    
    print("=" * 70)
    print("Test completed!")
    print("=" * 70)

if __name__ == "__main__":
    main()

