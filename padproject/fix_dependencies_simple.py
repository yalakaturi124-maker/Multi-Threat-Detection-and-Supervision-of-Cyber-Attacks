#!/usr/bin/env python3
"""
Simple Dependency Fixer - No Shell Commands Required
Works in any Python environment (Git Bash, PowerShell, etc.)
"""

import subprocess
import sys
import os

def install_package(package_spec):
    """Install a package using pip."""
    try:
        print(f"🔧 Installing {package_spec}...")
        result = subprocess.run([
            sys.executable, "-m", "pip", "install", package_spec
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"✅ {package_spec} installed successfully")
            return True
        else:
            print(f"❌ Failed to install {package_spec}")
            print(f"   Error: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error installing {package_spec}: {e}")
        return False

def uninstall_package(package_name):
    """Uninstall a package using pip."""
    try:
        print(f"🔧 Uninstalling {package_name}...")
        result = subprocess.run([
            sys.executable, "-m", "pip", "uninstall", package_name, "-y"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"✅ {package_name} uninstalled successfully")
            return True
        else:
            print(f"⚠️  {package_name} uninstall had issues (continuing)")
            return True  # Continue anyway
    except Exception as e:
        print(f"⚠️  Error uninstalling {package_name}: {e}")
        return True  # Continue anyway

def main():
    """Main dependency fix function."""
    print("🚀 Advanced Cybersecurity Detection System - Simple Dependency Fix")
    print("=" * 70)
    print("This script will fix your numpy issue and install all dependencies")
    print()
    
    # Step 1: Fix numpy first
    print("🔧 Step 1: Fixing numpy version conflict...")
    uninstall_package("numpy")
    
    # Install compatible numpy
    if not install_package("numpy>=1.24.0,<2.0.0"):
        print("❌ Critical: Failed to install numpy. Stopping here.")
        return False
    
    print()
    
    # Step 2: Install core dependencies
    print("🔧 Step 2: Installing core dependencies...")
    core_packages = [
        "pandas>=2.0.0,<3.0.0",
        "scikit-learn>=1.3.0,<2.0.0",
        "matplotlib>=3.7.0,<4.0.0",
        "fastapi>=0.100.0,<1.0.0",
        "uvicorn[standard]>=0.23.0,<1.0.0",
        "requests>=2.31.0,<3.0.0",
        "pyyaml>=6.0",
        "joblib>=1.3.0,<2.0.0"
    ]
    
    success_count = 0
    for package in core_packages:
        if install_package(package):
            success_count += 1
    
    print(f"✅ {success_count}/{len(core_packages)} core packages installed")
    
    print()
    
    # Step 3: Install optional dependencies
    print("🔧 Step 3: Installing optional dependencies...")
    optional_packages = [
        "scapy>=2.5.0",
        "plotly>=5.15.0,<6.0.0",
        "seaborn>=0.12.0,<1.0.0",
        "psutil>=5.9.0"
    ]
    
    for package in optional_packages:
        install_package(package)
    
    print()
    
    # Step 4: Create directories
    print("🔧 Step 4: Creating necessary directories...")
    directories = ["logs", "charts", "saved_models", "data"]
    
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"   ✅ Created {directory}/")
        else:
            print(f"   📁 {directory}/ already exists")
    
    print()
    
    # Step 5: Test imports
    print("🔧 Step 5: Testing key module imports...")
    test_modules = ["numpy", "pandas", "sklearn", "matplotlib", "fastapi"]
    
    import_success = 0
    for module in test_modules:
        try:
            __import__(module)
            print(f"   ✅ {module} import successful")
            import_success += 1
        except ImportError as e:
            print(f"   ❌ {module} import failed: {e}")
    
    print(f"✅ {import_success}/{len(test_modules)} modules imported successfully")
    
    print()
    print("🎉 Dependency fix completed!")
    print()
    print("📋 Next steps:")
    print("   1. Test the system: python quick_test.py")
    print("   2. If tests pass: python advanced_api.py")
    print("   3. Or use the web interface")
    
    return import_success >= len(test_modules) * 0.8

if __name__ == "__main__":
    success = main()
    if not success:
        print("\n❌ Some critical dependencies failed to install.")
        print("   Please check the errors above and try again.")
    sys.exit(0 if success else 1)
