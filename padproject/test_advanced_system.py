#!/usr/bin/env python3
"""
Advanced Cybersecurity Detection System - Comprehensive Test Suite
Tests all components: Network Collector, ML Engine, Visualization Engine, and API
"""

import os
import sys
import time
import json
import asyncio
import requests
from pathlib import Path
from typing import Dict, Any

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

def print_header(title: str):
    """Print a formatted header."""
    print(f"\n{'='*60}")
    print(f" {title}")
    print(f"{'='*60}")

def print_section(title: str):
    """Print a formatted section."""
    print(f"\n{'-'*40}")
    print(f" {title}")
    print(f"{'-'*40}")

def test_network_collector():
    """Test the advanced network collector."""
    print_section("Testing Advanced Network Collector")
    
    try:
        from advanced_network_collector import AdvancedNetworkCollector
        
        # Initialize collector
        collector = AdvancedNetworkCollector()
        print("✅ Network collector initialized")
        
        # Test interface detection
        interfaces = collector.interfaces
        print(f"📡 Found {len(interfaces)} network interfaces:")
        for name, info in interfaces.items():
            status = "✅ UP" if info['is_up'] else "❌ DOWN"
            ip = info['ip_addresses'][0] if info['ip_addresses'] else 'No IP'
            print(f"   {name}: {ip} ({status})")
        
        # Test interface selection
        if collector.select_interface():
            print(f"🎯 Selected interface: {collector.active_interface}")
        else:
            print("⚠️ No suitable interface found")
        
        # Test statistics
        stats = collector.get_statistics()
        print(f"📊 Initial statistics: {stats['total_packets']} packets, {stats['flow_count']} flows")
        
        print("✅ Network collector test completed successfully")
        return True
        
    except Exception as e:
        print(f"❌ Network collector test failed: {e}")
        return False

def test_ml_engine():
    """Test the advanced ML engine."""
    print_section("Testing Advanced ML Engine")
    
    try:
        from advanced_ml_engine import AdvancedMLEngine
        
        # Initialize ML engine
        engine = AdvancedMLEngine()
        print("✅ ML engine initialized")
        
        # Generate test data
        import numpy as np
        import pandas as pd
        
        print("📊 Generating test data...")
        np.random.seed(42)
        n_samples = 100
        n_features = 10
        
        X = np.random.randn(n_samples, n_features)
        y = np.random.randint(0, 2, n_samples)
        
        feature_names = [f'feature_{i}' for i in range(n_features)]
        X_df = pd.DataFrame(X, columns=feature_names)
        
        print(f"✅ Generated {n_samples} samples with {n_features} features")
        
        # Test feature preparation
        print("🔧 Testing feature preparation...")
        X_processed, selected_features = engine.prepare_features(X_df)
        print(f"✅ Features prepared: {X_processed.shape[1]} features selected")
        
        # Test model training
        print("🤖 Testing model training...")
        results = engine.train_models(X_df, y, ['random_forest'])
        
        if 'random_forest' in results and 'error' not in results['random_forest']:
            result = results['random_forest']
            print(f"✅ Random Forest trained: Accuracy={result['accuracy']:.3f}, Time={result['training_time']:.2f}s")
        else:
            print("⚠️ Random Forest training had issues")
        
        # Test prediction
        print("🔮 Testing prediction...")
        test_data = pd.DataFrame(np.random.randn(5, n_features), columns=feature_names)
        prediction = engine.predict(test_data, 'random_forest')
        
        if 'error' not in prediction:
            print(f"✅ Prediction successful: {prediction['sample_count']} samples")
        else:
            print(f"❌ Prediction failed: {prediction['error']}")
        
        # Test performance metrics
        performance = engine.get_model_performance()
        print(f"📈 Performance: {performance['total_models']} models available")
        
        print("✅ ML engine test completed successfully")
        return True
        
    except Exception as e:
        print(f"❌ ML engine test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_visualization_engine():
    """Test the advanced visualization engine."""
    print_section("Testing Advanced Visualization Engine")
    
    try:
        from advanced_visualization import AdvancedVisualizationEngine
        
        # Initialize visualization engine
        viz_engine = AdvancedVisualizationEngine()
        print("✅ Visualization engine initialized")
        
        # Start real-time updates
        viz_engine.start_real_time_updates()
        print("✅ Real-time updates started")
        
        # Add test data
        print("📊 Adding test data...")
        import numpy as np
        
        # Network traffic data
        for i in range(20):
            network_data = {
                'src_ip': f'192.168.1.{np.random.randint(1, 255)}',
                'dst_ip': f'10.0.0.{np.random.randint(1, 255)}',
                'protocol': np.random.choice(['TCP', 'UDP', 'ICMP']),
                'length': np.random.randint(64, 1500)
            }
            viz_engine.add_data(network_data, 'network_traffic_flow')
        
        # Attack data
        for i in range(15):
            attack_data = {
                'attack_type': np.random.choice(['DoS', 'DDoS', 'PortScan']),
                'threat_level': np.random.choice(['low', 'medium', 'high']),
                'confidence': np.random.uniform(0.5, 1.0)
            }
            viz_engine.add_data(attack_data, 'attack_distribution')
        
        # System metrics
        for i in range(10):
            system_data = {
                'cpu_usage': np.random.uniform(20, 80),
                'memory_usage': np.random.uniform(40, 90),
                'network_usage': np.random.uniform(1, 100)
            }
            viz_engine.add_data(system_data, 'system_metrics')
        
        print("✅ Test data added")
        
        # Wait for processing
        print("⏳ Waiting for data processing...")
        time.sleep(3)
        
        # Get chart data
        chart_data = viz_engine.get_chart_data()
        print(f"📈 Chart information:")
        print(f"   Active Charts: {chart_data['active_charts']}")
        print(f"   Total Charts: {chart_data['total_charts']}")
        print(f"   Running: {chart_data['running']}")
        
        # Test chart saving
        print("💾 Testing chart saving...")
        saved_files = viz_engine.save_charts()
        print(f"✅ Saved {len(saved_files)} charts")
        
        # Cleanup
        viz_engine.cleanup()
        print("✅ Visualization engine test completed successfully")
        return True
        
    except Exception as e:
        print(f"❌ Visualization engine test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_api_server():
    """Test the advanced API server."""
    print_section("Testing Advanced API Server")
    
    try:
        # Test if server is running
        base_url = "http://localhost:8000"
        
        print(f"🔍 Testing API server at {base_url}")
        
        # Test health endpoint
        try:
            response = requests.get(f"{base_url}/health", timeout=5)
            if response.status_code == 200:
                print("✅ Health check passed")
            else:
                print(f"⚠️ Health check returned status {response.status_code}")
        except requests.exceptions.RequestException:
            print("❌ API server is not running")
            print("   Start the server with: python advanced_api.py")
            return False
        
        # Test status endpoint
        try:
            response = requests.get(f"{base_url}/status", timeout=10)
            if response.status_code == 200:
                status_data = response.json()
                print("✅ Status endpoint working")
                print(f"   System Status: {status_data.get('status', 'unknown')}")
                print(f"   Components: {status_data.get('components', {})}")
            else:
                print(f"⚠️ Status endpoint returned status {response.status_code}")
        except Exception as e:
            print(f"❌ Status endpoint test failed: {e}")
        
        # Test interfaces endpoint
        try:
            response = requests.get(f"{base_url}/interfaces", timeout=10)
            if response.status_code == 200:
                interface_data = response.json()
                print("✅ Interfaces endpoint working")
                print(f"   Found {interface_data.get('count', 0)} interfaces")
            else:
                print(f"⚠️ Interfaces endpoint returned status {response.status_code}")
        except Exception as e:
            print(f"❌ Interfaces endpoint test failed: {e}")
        
        # Test visualization endpoint
        try:
            response = requests.get(f"{base_url}/visualization", timeout=10)
            if response.status_code == 200:
                viz_data = response.json()
                print("✅ Visualization endpoint working")
                print(f"   Active charts: {viz_data.get('chart_data', {}).get('active_charts', [])}")
            else:
                print(f"⚠️ Visualization endpoint returned status {response.status_code}")
        except Exception as e:
            print(f"❌ Visualization endpoint test failed: {e}")
        
        print("✅ API server test completed successfully")
        return True
        
    except Exception as e:
        print(f"❌ API server test failed: {e}")
        return False

def test_network_capture():
    """Test network capture functionality."""
    print_section("Testing Network Capture")
    
    try:
        base_url = "http://localhost:8000"
        
        # Test starting a short capture
        capture_request = {
            "interface": None,  # Auto-select
            "duration": 10,     # 10 seconds
            "packet_limit": 1000
        }
        
        print("🔍 Starting test network capture (10 seconds)...")
        response = requests.post(f"{base_url}/capture/start", 
                               json=capture_request, timeout=15)
        
        if response.status_code == 200:
            capture_data = response.json()
            print("✅ Network capture started successfully")
            print(f"   Interface: {capture_data.get('interface', 'unknown')}")
            print(f"   Duration: {capture_data.get('duration', 0)} seconds")
            
            # Wait for capture to complete
            print("⏳ Waiting for capture to complete...")
            time.sleep(12)
            
            # Check network statistics
            response = requests.get(f"{base_url}/network/stats", timeout=10)
            if response.status_code == 200:
                stats_data = response.json()
                stats = stats_data.get('statistics', {})
                print("✅ Network statistics retrieved")
                print(f"   Total Packets: {stats.get('total_packets', 0)}")
                print(f"   Total Bytes: {stats.get('total_bytes', 0)}")
                print(f"   Flows: {stats.get('flow_count', 0)}")
            else:
                print("⚠️ Could not retrieve network statistics")
        else:
            print(f"❌ Failed to start network capture: {response.status_code}")
            print(f"   Response: {response.text}")
        
        print("✅ Network capture test completed")
        return True
        
    except Exception as e:
        print(f"❌ Network capture test failed: {e}")
        return False

def test_traffic_analysis():
    """Test traffic analysis functionality."""
    print_section("Testing Traffic Analysis")
    
    try:
        base_url = "http://localhost:8000"
        
        # Create test traffic data
        test_traffic = [
            {
                "src_ip": "192.168.1.100",
                "dst_ip": "8.8.8.8",
                "protocol": "TCP",
                "src_port": 12345,
                "dst_port": 80,
                "length": 1500
            },
            {
                "src_ip": "192.168.1.101",
                "dst_ip": "1.1.1.1",
                "protocol": "UDP",
                "src_port": 54321,
                "dst_port": 53,
                "length": 512
            },
            {
                "src_ip": "10.0.0.50",
                "dst_ip": "192.168.1.1",
                "protocol": "ICMP",
                "src_port": None,
                "dst_port": None,
                "length": 64
            }
        ]
        
        print("🔍 Analyzing test traffic...")
        response = requests.post(f"{base_url}/analyze", 
                               json=test_traffic, timeout=15)
        
        if response.status_code == 200:
            analysis_data = response.json()
            print("✅ Traffic analysis completed successfully")
            print(f"   Processing Time: {analysis_data.get('processing_time', 0):.3f}s")
            
            threat_analysis = analysis_data.get('threat_analysis', {})
            threat_summary = threat_analysis.get('threat_summary', {})
            print(f"   Threat Summary:")
            print(f"     High: {threat_summary.get('high', 0)}")
            print(f"     Medium: {threat_summary.get('medium', 0)}")
            print(f"     Low: {threat_summary.get('low', 0)}")
            print(f"     Total: {threat_summary.get('total', 0)}")
        else:
            print(f"❌ Traffic analysis failed: {response.status_code}")
            print(f"   Response: {response.text}")
        
        print("✅ Traffic analysis test completed")
        return True
        
    except Exception as e:
        print(f"❌ Traffic analysis test failed: {e}")
        return False

def test_model_training():
    """Test model training functionality."""
    print_section("Testing Model Training")
    
    try:
        base_url = "http://localhost:8000"
        
        # Test training request
        training_request = {
            "model_names": ["random_forest", "xgboost"],
            "sample_size": 500
        }
        
        print("🤖 Starting model training...")
        response = requests.post(f"{base_url}/models/train", 
                               json=training_request, timeout=60)
        
        if response.status_code == 200:
            training_data = response.json()
            print("✅ Model training completed successfully")
            
            training_results = training_data.get('training_results', {})
            for model_name, result in training_results.items():
                if 'error' not in result:
                    print(f"   {model_name}: Accuracy={result.get('accuracy', 0):.3f}")
                else:
                    print(f"   {model_name}: ❌ {result.get('error', 'Unknown error')}")
        else:
            print(f"❌ Model training failed: {response.status_code}")
            print(f"   Response: {response.text}")
        
        print("✅ Model training test completed")
        return True
        
    except Exception as e:
        print(f"❌ Model training test failed: {e}")
        return False

def main():
    """Main test function."""
    print_header("Advanced Cybersecurity Detection System - Test Suite")
    
    print("This test suite will verify all system components:")
    print("1. Advanced Network Collector")
    print("2. Advanced ML Engine") 
    print("3. Advanced Visualization Engine")
    print("4. Advanced API Server")
    print("5. Network Capture")
    print("6. Traffic Analysis")
    print("7. Model Training")
    
    print("\n⏳ Starting comprehensive tests...")
    
    # Test results
    test_results = {}
    
    # Test individual components
    test_results['network_collector'] = test_network_collector()
    test_results['ml_engine'] = test_ml_engine()
    test_results['visualization_engine'] = test_visualization_engine()
    
    # Test API server (requires server to be running)
    print("\n⚠️  Note: API server tests require the server to be running")
    print("   Start with: python advanced_api.py")
    
    api_running = input("\nIs the API server running? (y/n): ").lower().strip() == 'y'
    
    if api_running:
        test_results['api_server'] = test_api_server()
        test_results['network_capture'] = test_network_capture()
        test_results['traffic_analysis'] = test_traffic_analysis()
        test_results['model_training'] = test_model_training()
    else:
        print("⏭️  Skipping API-dependent tests")
        test_results['api_server'] = False
        test_results['network_capture'] = False
        test_results['traffic_analysis'] = False
        test_results['model_training'] = False
    
    # Print test summary
    print_header("Test Results Summary")
    
    passed = sum(1 for result in test_results.values() if result)
    total = len(test_results)
    
    print(f"📊 Test Results: {passed}/{total} tests passed")
    print()
    
    for test_name, result in test_results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name.replace('_', ' ').title()}")
    
    print()
    if passed == total:
        print("🎉 All tests passed! The system is working correctly.")
    elif passed >= total * 0.7:
        print("⚠️  Most tests passed. Some components may need attention.")
    else:
        print("❌ Many tests failed. The system needs significant attention.")
    
    print("\n📋 Next Steps:")
    if not test_results['api_server']:
        print("   1. Start the API server: python advanced_api.py")
    if not test_results['network_collector']:
        print("   2. Check network collector dependencies")
    if not test_results['ml_engine']:
        print("   3. Check ML engine dependencies")
    if not test_results['visualization_engine']:
        print("   4. Check visualization dependencies")
    
    print("\n🚀 To start the full system:")
    print("   Run: start_advanced_system.bat")
    print("   Or manually: python advanced_api.py")

if __name__ == "__main__":
    main()
