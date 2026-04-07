#!/usr/bin/env python3
"""
Quick Test for Advanced Cybersecurity Detection System
Tests core functionality without full web interface
"""

import os
import sys
import time
from pathlib import Path

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

def test_network_collector():
    """Test the network collector component."""
    print("🔍 Testing Network Collector...")
    try:
        from advanced_network_collector import AdvancedNetworkCollector
        
        collector = AdvancedNetworkCollector()
        print("✅ Network collector initialized")
        
        interfaces = collector.interfaces
        print(f"📡 Found {len(interfaces)} network interfaces")
        
        for name, info in interfaces.items():
            status = "✅ UP" if info['is_up'] else "❌ DOWN"
            ip = info['ip_addresses'][0] if info['ip_addresses'] else 'No IP'
            print(f"   {name}: {ip} ({status})")
        
        return True
    except Exception as e:
        print(f"❌ Network collector test failed: {e}")
        return False

def test_ml_engine():
    """Test the ML engine component."""
    print("\n🤖 Testing ML Engine...")
    try:
        from advanced_ml_engine import AdvancedMLEngine
        
        engine = AdvancedMLEngine()
        print("✅ ML engine initialized")
        
        # Test with minimal data
        import numpy as np
        import pandas as pd
        
        X = np.random.randn(50, 5)
        y = np.random.randint(0, 2, 50)
        X_df = pd.DataFrame(X, columns=[f'feature_{i}' for i in range(5)])
        
        print("✅ Test data generated")
        
        # Test feature preparation
        X_processed, features = engine.prepare_features(X_df)
        print(f"✅ Features prepared: {X_processed.shape[1]} features")
        
        return True
    except Exception as e:
        print(f"❌ ML engine test failed: {e}")
        return False

def test_visualization_engine():
    """Test the visualization engine component."""
    print("\n📊 Testing Visualization Engine...")
    try:
        from advanced_visualization import AdvancedVisualizationEngine
        
        viz_engine = AdvancedVisualizationEngine()
        print("✅ Visualization engine initialized")
        
        # Add some test data
        import numpy as np
        
        for i in range(10):
            data = {
                'src_ip': f'192.168.1.{np.random.randint(1, 255)}',
                'dst_ip': f'10.0.0.{np.random.randint(1, 255)}',
                'protocol': np.random.choice(['TCP', 'UDP', 'ICMP'])
            }
            viz_engine.add_data(data, 'network_traffic_flow')
        
        print("✅ Test data added")
        
        # Get chart data
        chart_data = viz_engine.get_chart_data()
        print(f"✅ Chart data retrieved: {chart_data['total_charts']} charts")
        
        viz_engine.cleanup()
        return True
    except Exception as e:
        print(f"❌ Visualization engine test failed: {e}")
        return False

def test_api_server():
    """Test if the API server can start."""
    print("\n🌐 Testing API Server...")
    try:
        # Test if we can import the API
        from advanced_api import AdvancedCybersecurityAPI
        
        print("✅ API server can be imported")
        
        # Test configuration loading
        import yaml
        with open('advanced_config.yaml', 'r') as f:
            config = yaml.safe_load(f)
        print("✅ Configuration loaded")
        
        return True
    except Exception as e:
        print(f"❌ API server test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🚀 Advanced Cybersecurity Detection System - Quick Test")
    print("=" * 60)
    
    tests = [
        ("Network Collector", test_network_collector),
        ("ML Engine", test_ml_engine),
        ("Visualization Engine", test_visualization_engine),
        ("API Server", test_api_server)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            results[test_name] = False
    
    # Print results
    print("\n" + "=" * 60)
    print("📊 Test Results Summary")
    print("=" * 60)
    
    passed = sum(1 for result in results.values() if result)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The system is ready to use.")
        print("\n🚀 To start the full system:")
        print("   python advanced_api.py")
    else:
        print("⚠️  Some tests failed. Check the errors above.")
        print("\n🔧 To troubleshoot:")
        print("   pip install -r advanced_requirements.txt")
        print("   python test_advanced_system.py")

if __name__ == "__main__":
    main()
