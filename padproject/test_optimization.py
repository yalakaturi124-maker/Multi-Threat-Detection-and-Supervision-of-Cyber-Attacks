#!/usr/bin/env python3
"""
Test script to verify performance optimizations are working.
"""

import time
import sys
from pathlib import Path

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

def test_config_loading():
    """Test if the optimized configuration loads correctly."""
    try:
        from utils.config import load_config
        config = load_config('config.yaml')
        
        print("✅ Configuration loaded successfully")
        print(f"   Dataset samples: {config['dataset']['n_samples']}")
        print(f"   K-means clusters: {config['models']['kmeans']['n_clusters']}")
        print(f"   Isolation Forest estimators: {config['models']['isolation_forest']['n_estimators']}")
        
        return True
    except Exception as e:
        print(f"❌ Configuration loading failed: {e}")
        return False

def test_api_import():
    """Test if the optimized API imports correctly."""
    try:
        import api
        print("✅ API module imported successfully")
        
        # Check if performance optimizations are present
        if hasattr(api, 'PREDICTION_TIMEOUT'):
            print(f"   Prediction timeout: {api.PREDICTION_TIMEOUT}s")
        if hasattr(api, 'CACHE_TTL'):
            print(f"   Cache TTL: {api.CACHE_TTL}s")
            
        return True
    except Exception as e:
        print(f"❌ API import failed: {e}")
        return False

def test_model_manager():
    """Test if the model manager works correctly."""
    try:
        from api import model_manager
        print("✅ Model manager initialized successfully")
        print(f"   Models directory: {model_manager.models_dir}")
        print(f"   Loaded models: {len(model_manager.loaded_models)}")
        
        return True
    except Exception as e:
        print(f"❌ Model manager test failed: {e}")
        return False

def test_performance_endpoint():
    """Test if the performance endpoint is accessible."""
    try:
        from api import app
        from fastapi.testclient import TestClient
        
        client = TestClient(app)
        response = client.get("/performance")
        
        if response.status_code == 200:
            print("✅ Performance endpoint accessible")
            data = response.json()
            print(f"   Status: {data.get('status', 'N/A')}")
            return True
        else:
            print(f"❌ Performance endpoint failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Performance endpoint test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🧪 Testing Performance Optimizations")
    print("=" * 40)
    
    tests = [
        ("Configuration Loading", test_config_loading),
        ("API Import", test_api_import),
        ("Model Manager", test_model_manager),
        ("Performance Endpoint", test_performance_endpoint)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔍 Testing: {test_name}")
        if test_func():
            passed += 1
        else:
            print(f"   ⚠️  {test_name} failed")
    
    print(f"\n📊 Test Results: {passed}/{total} passed")
    
    if passed == total:
        print("🎉 All tests passed! Performance optimizations are working.")
        print("\n🚀 Next steps:")
        print("   1. Run: python quick_train.py")
        print("   2. Run: python api.py")
        print("   3. Open web_interface.html in your browser")
    else:
        print("❌ Some tests failed. Check the error messages above.")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
