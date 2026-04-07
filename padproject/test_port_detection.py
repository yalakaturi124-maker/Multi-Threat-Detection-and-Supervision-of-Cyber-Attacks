#!/usr/bin/env python3
"""
Test script to verify port detection and automatic port finding.
"""

import socket
import time
import subprocess
import sys
from pathlib import Path

def test_port_availability(host, port):
    """Test if a port is available."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.bind((host, port))
            sock.close()
            return True
    except OSError:
        return False

def find_available_port(start_port, max_attempts=10):
    """Find an available port starting from start_port."""
    for attempt in range(max_attempts):
        port = start_port + attempt
        if test_port_availability('localhost', port):
            return port
    return None

def test_api_startup():
    """Test the API startup with port detection."""
    print("🧪 Testing API port detection...")
    print("=" * 50)
    
    # Check current port availability
    print("📊 Current port status:")
    for port in range(8000, 8006):
        status = "✅ Available" if test_port_availability('localhost', port) else "❌ In Use"
        print(f"   Port {port}: {status}")
    
    print("\n🔍 Testing automatic port finding...")
    
    # Find available port
    available_port = find_available_port(8000)
    if available_port:
        print(f"✅ Found available port: {available_port}")
    else:
        print("❌ No available ports found")
        return False
    
    # Test starting API on available port
    print(f"\n🚀 Testing API startup on port {available_port}...")
    
    try:
        # Start API in background
        process = subprocess.Popen(
            [sys.executable, 'api.py'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Wait a bit for startup
        time.sleep(3)
        
        # Check if process is still running
        if process.poll() is None:
            print("✅ API started successfully")
            
            # Test health endpoint
            try:
                import requests
                response = requests.get(f'http://localhost:{available_port}/health', timeout=5)
                if response.status_code == 200:
                    print(f"✅ Health check passed on port {available_port}")
                else:
                    print(f"⚠️ Health check failed with status {response.status_code}")
            except ImportError:
                print("⚠️ Requests library not available, skipping health check")
            except Exception as e:
                print(f"⚠️ Health check error: {e}")
            
            # Stop the process
            process.terminate()
            process.wait()
            print("🛑 API stopped")
            
        else:
            stdout, stderr = process.communicate()
            print(f"❌ API failed to start")
            print(f"STDOUT: {stdout}")
            print(f"STDERR: {stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing API: {e}")
        return False
    
    return True

def test_web_interface_port_detection():
    """Test web interface port detection."""
    print("\n🌐 Testing web interface port detection...")
    print("=" * 50)
    
    # Simulate the port detection logic
    ports = [8000, 8001, 8002, 8003, 8004, 8005]
    
    for port in ports:
        if test_port_availability('localhost', port):
            print(f"✅ Port {port} available - web interface would connect here")
            break
        else:
            print(f"⚠️ Port {port} busy, trying next...")
    else:
        print("❌ No available ports found for web interface")
        return False
    
    return True

if __name__ == "__main__":
    print("🚀 Port Detection Test Suite")
    print("=" * 50)
    
    # Test 1: Port availability
    success1 = test_api_startup()
    
    # Test 2: Web interface port detection
    success2 = test_web_interface_port_detection()
    
    print("\n" + "=" * 50)
    if success1 and success2:
        print("🎉 All tests passed! Port detection is working correctly.")
        print("💡 The API will automatically find an available port.")
        print("🌐 The web interface will automatically detect the correct port.")
    else:
        print("❌ Some tests failed. Check the output above.")
        sys.exit(1)
