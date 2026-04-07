#!/usr/bin/env python3
"""
Simple test script to test the prediction endpoint.
"""

import requests
import json

def test_prediction():
    """Test the prediction endpoint."""
    url = "http://localhost:8000/predict"
    
    # Test data
    data = {
        "data": [{
            "src_ip": "192.168.1.100",
            "dst_ip": "10.0.0.1",
            "src_mac": "00:1B:44:11:3A:B1",
            "dst_mac": "00:1B:44:11:3A:C1",
            "protocol": "TCP",
            "tcp_flags": "SYN",
            "src_port": 1024,
            "dst_port": 80,
            "packet_size": 64,
            "packet_count": 1,
            "byte_count": 64,
            "flow_duration": 0.1
        }],
        "model_name": "ensemble"
    }
    
    try:
        print("🧪 Testing prediction endpoint...")
        print(f"URL: {url}")
        print(f"Data: {json.dumps(data, indent=2)}")
        
        # Make request
        response = requests.post(url, json=data, timeout=15)
        
        print(f"\n📊 Response Status: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n✅ Prediction successful!")
            print(f"Model used: {result.get('model_name')}")
            print(f"Predictions: {result.get('predictions')}")
            print(f"Confidence scores: {result.get('confidence_scores')}")
            print(f"Timestamp: {result.get('timestamp')}")
        else:
            print(f"\n❌ Prediction failed!")
            print(f"Error: {response.text}")
            
    except requests.exceptions.Timeout:
        print("❌ Request timed out (took too long)")
    except requests.exceptions.ConnectionError:
        print("❌ Connection error - make sure the API server is running")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_prediction()
