#!/usr/bin/env python3
"""
Test client for the Cybersecurity Attack Detection API.
This script demonstrates how to use the API for making predictions.
"""

import requests
import json
import time
from typing import List, Dict, Any

class APIClient:
    """Client for interacting with the Cybersecurity Detection API."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        Initialize API client.
        
        Parameters:
        -----------
        base_url : str
            Base URL of the API
        """
        self.base_url = base_url
        self.session = requests.Session()
    
    def health_check(self) -> Dict[str, Any]:
        """Check API health."""
        try:
            response = self.session.get(f"{self.base_url}/health")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Health check failed: {e}")
            return {}
    
    def list_models(self) -> List[str]:
        """List available models."""
        try:
            response = self.session.get(f"{self.base_url}/models")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Failed to list models: {e}")
            return []
    
    def get_model_info(self, model_name: str) -> Dict[str, Any]:
        """Get information about a specific model."""
        try:
            response = self.session.get(f"{self.base_url}/models/{model_name}")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Failed to get model info: {e}")
            return {}
    
    def predict(self, data: List[Dict[str, Any]], model_name: str = "ensemble") -> Dict[str, Any]:
        """
        Make predictions on network traffic data.
        
        Parameters:
        -----------
        data : List[Dict[str, Any]]
            List of network traffic data dictionaries
        model_name : str
            Name of the model to use
            
        Returns:
        --------
        Dict[str, Any]
            Prediction results
        """
        request_data = {
            "data": data,
            "model_name": model_name
        }
        
        try:
            response = self.session.post(
                f"{self.base_url}/predict",
                json=request_data,
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Prediction failed: {e}")
            return {}
    
    def predict_batch(self, requests_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Make batch predictions on multiple requests.
        
        Parameters:
        -----------
        requests_data : List[Dict[str, Any]]
            List of prediction requests
            
        Returns:
        --------
        List[Dict[str, Any]]
            List of prediction results
        """
        try:
            response = self.session.post(
                f"{self.base_url}/predict/batch",
                json=requests_data,
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Batch prediction failed: {e}")
            return []

def generate_sample_data(n_samples: int = 5) -> List[Dict[str, Any]]:
    """
    Generate sample network traffic data for testing.
    
    Parameters:
    -----------
    n_samples : int
        Number of samples to generate
        
    Returns:
    --------
    List[Dict[str, Any]]
        List of sample network traffic data
    """
    import random
    
    # Sample data for demonstration
    sample_data = []
    
    for i in range(n_samples):
        # Generate random network traffic data
        sample = {
            "src_ip": f"192.168.1.{random.randint(1, 254)}",
            "dst_ip": f"10.0.0.{random.randint(1, 254)}",
            "src_mac": f"00:1B:44:11:3A:B{random.randint(0, 9)}",
            "dst_mac": f"00:1B:44:11:3A:C{random.randint(0, 9)}",
            "protocol": random.choice(["TCP", "UDP", "ICMP"]),
            "tcp_flags": random.choice(["SYN", "ACK", "FIN", "RST"]),
            "src_port": random.randint(1024, 65535),
            "dst_port": random.choice([80, 443, 22, 21, 25, 53]),
            "packet_size": random.randint(64, 1500),
            "packet_count": random.randint(1, 100),
            "byte_count": random.randint(100, 10000),
            "flow_duration": round(random.uniform(0.1, 60.0), 2),
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ")
        }
        sample_data.append(sample)
    
    return sample_data

def main():
    """Main function to demonstrate API usage."""
    print("Cybersecurity Attack Detection API - Test Client")
    print("=" * 50)
    
    # Initialize client
    client = APIClient()
    
    # Check API health
    print("\n1. Checking API health...")
    health = client.health_check()
    if health:
        print(f"   Status: {health.get('status', 'Unknown')}")
        print(f"   Models loaded: {health.get('models_loaded', 0)}")
        print(f"   Timestamp: {health.get('timestamp', 'Unknown')}")
    else:
        print("   API is not responding. Make sure the server is running.")
        print("   Run: python api.py")
        return
    
    # List available models
    print("\n2. Listing available models...")
    models = client.list_models()
    if models:
        print(f"   Available models: {', '.join(models)}")
        
        # Get info for first model
        if models:
            model_info = client.get_model_info(models[0])
            if model_info:
                print(f"   Model '{models[0]}' info:")
                print(f"     Type: {model_info.get('model_type', 'Unknown')}")
                print(f"     Size: {model_info.get('file_size_mb', 0)} MB")
                print(f"     Has scaler: {model_info.get('has_scaler', False)}")
                print(f"     Has PCA: {model_info.get('has_pca', False)}")
    else:
        print("   No models available. Train models first using main.py")
        return
    
    # Generate sample data
    print("\n3. Generating sample network traffic data...")
    sample_data = generate_sample_data(5)
    print(f"   Generated {len(sample_data)} samples")
    
    # Display first sample
    print("   First sample:")
    for key, value in sample_data[0].items():
        print(f"     {key}: {value}")
    
    # Make predictions
    if models:
        print(f"\n4. Making predictions using model '{models[0]}'...")
        predictions = client.predict(sample_data, models[0])
        
        if predictions:
            print(f"   Model used: {predictions.get('model_name', 'Unknown')}")
            print(f"   Predictions: {predictions.get('predictions', [])}")
            print(f"   Timestamp: {predictions.get('timestamp', 'Unknown')}")
            
            if predictions.get('probabilities'):
                print(f"   Probabilities: {predictions.get('probabilities', [])}")
            
            if predictions.get('confidence_scores'):
                print(f"   Confidence scores: {predictions.get('confidence_scores', [])}")
            
            # Interpret predictions
            print("\n   Prediction interpretation:")
            for i, pred in enumerate(predictions.get('predictions', [])):
                status = "ATTACK" if pred == 1 else "NORMAL"
                confidence = predictions.get('confidence_scores', [0])[i] if predictions.get('confidence_scores') else "N/A"
                print(f"     Sample {i+1}: {status} (confidence: {confidence})")
        else:
            print("   Prediction failed")
    
    # Test batch prediction
    print("\n5. Testing batch prediction...")
    batch_requests = [
        {"data": sample_data[:2], "model_name": models[0] if models else "ensemble"},
        {"data": sample_data[2:], "model_name": models[0] if models else "ensemble"}
    ]
    
    batch_results = client.predict_batch(batch_requests)
    if batch_results:
        print(f"   Batch predictions completed: {len(batch_results)} results")
        for i, result in enumerate(batch_results):
            print(f"     Batch {i+1}: {len(result.get('predictions', []))} predictions")
    else:
        print("   Batch prediction failed")
    
    print("\n" + "=" * 50)
    print("Test completed!")

if __name__ == "__main__":
    main()
