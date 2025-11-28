import sys
import os

# Add the current directory to sys.path so we can import ai.backend
sys.path.append(os.getcwd())

from ai.backend import query_metrics

def test_connection():
    print("Testing Grafana connection...")
    # Simple query to check if Prometheus is up
    query = "up"
    result = query_metrics(query)
    
    if result.get("status") == "success":
        print("✅ Connection successful!")
        print(f"Data received: {str(result['data'])[:100]}...")
    else:
        print("❌ Connection failed!")
        print(f"Error: {result.get('message')}")
        sys.exit(1)

if __name__ == "__main__":
    test_connection()
