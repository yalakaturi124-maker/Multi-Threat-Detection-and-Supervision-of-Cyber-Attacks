#!/usr/bin/env python3
"""
Dependency Fix Script for Advanced Cybersecurity Detection System
Resolves version conflicts and ensures compatibility
"""

import subprocess
import sys
import os

def run_command(command, description):
    """Run a command and handle errors."""
    print(f"🔧 {description}...")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {description} completed successfully")
            return True
        else:
            print(f"❌ {description} failed:")
            print(f"   Error: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ {description} failed with exception: {e}")
        return False

def check_python_version():
    """Check Python version compatibility."""
    print("🐍 Checking Python version...")
    version = sys.version_info
    print(f"   Python {version.major}.{version.minor}.{version.micro}")
    
    if version.major == 3 and version.minor >= 8:
        print("✅ Python version is compatible")
        return True
    else:
        print("❌ Python 3.8+ is required")
        return False

def fix_numpy_conflict():
    """Fix numpy version conflict."""
    print("🔧 Fixing numpy version conflict...")
    
    # First, uninstall current numpy
    if run_command("pip uninstall numpy -y", "Uninstalling current numpy"):
        print("   Current numpy uninstalled")
    
    # Install compatible version
    if run_command("pip install 'numpy>=1.24.0,<2.0.0'", "Installing compatible numpy"):
        print("   Compatible numpy installed")
        return True
    else:
        print("   Failed to install compatible numpy")
        return False

def install_core_dependencies():
    """Install core dependencies with compatible versions."""
    dependencies = [
        ("scikit-learn>=1.3.0,<2.0.0", "scikit-learn"),
        ("pandas>=2.0.0,<3.0.0", "pandas"),
        ("scipy>=1.10.0,<2.0.0", "scipy"),
        ("matplotlib>=3.7.0,<4.0.0", "matplotlib"),
        ("seaborn>=0.12.0,<1.0.0", "seaborn"),
        ("plotly>=5.15.0,<6.0.0", "plotly"),
        ("fastapi>=0.100.0,<1.0.0", "fastapi"),
        ("uvicorn[standard]>=0.23.0,<1.0.0", "uvicorn"),
        ("psutil>=5.9.0", "psutil"),
        ("pyyaml>=6.0", "pyyaml"),
        ("joblib>=1.3.0,<2.0.0", "joblib"),
        ("requests>=2.31.0,<3.0.0", "requests"),
        ("httpx>=0.24.0,<1.0.0", "httpx")
    ]
    
    success_count = 0
    for package_spec, package_name in dependencies:
        if run_command(f"pip install '{package_spec}'", f"Installing {package_name}"):
            success_count += 1
        else:
            print(f"   ⚠️  {package_name} installation failed, continuing...")
    
    print(f"✅ {success_count}/{len(dependencies)} core dependencies installed")
    return success_count >= len(dependencies) * 0.8  # 80% success rate

def install_optional_dependencies():
    """Install optional dependencies."""
    optional_deps = [
        ("scapy>=2.5.0", "scapy (network capture)"),
        ("pyshark>=0.6.0", "pyshark (network analysis)"),
        ("xgboost>=1.7.0,<2.0.0", "xgboost (ML)"),
        ("lightgbm>=4.0.0,<5.0.0", "lightgbm (ML)")
    ]
    
    print("🔧 Installing optional dependencies...")
    for package_spec, description in optional_deps:
        if run_command(f"pip install '{package_spec}'", f"Installing {description}"):
            print(f"   ✅ {description} installed")
        else:
            print(f"   ⚠️  {description} installation failed (optional)")
    
    return True

def create_directories():
    """Create necessary directories."""
    directories = ["logs", "charts", "saved_models", "data"]
    
    print("📁 Creating necessary directories...")
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"   ✅ Created {directory}/")
        else:
            print(f"   📁 {directory}/ already exists")
    
    return True

def test_imports():
    """Test if key modules can be imported."""
    print("🧪 Testing module imports...")
    
    test_modules = [
        ("numpy", "numpy"),
        ("pandas", "pandas"),
        ("sklearn", "scikit-learn"),
        ("matplotlib", "matplotlib"),
        ("fastapi", "fastapi"),
        ("uvicorn", "uvicorn")
    ]
    
    success_count = 0
    for module_name, display_name in test_modules:
        try:
            __import__(module_name)
            print(f"   ✅ {display_name} import successful")
            success_count += 1
        except ImportError as e:
            print(f"   ❌ {display_name} import failed: {e}")
    
    print(f"✅ {success_count}/{len(test_modules)} modules imported successfully")
    return success_count >= len(test_modules) * 0.8

def main():
    """Main dependency fix function."""
    print("🚀 Advanced Cybersecurity Detection System - Dependency Fix")
    print("=" * 70)
    
    # Check Python version
    if not check_python_version():
        print("❌ Python version incompatible. Please upgrade to Python 3.8+")
        return False
    
    print()
    
    # Fix numpy conflict
    if not fix_numpy_conflict():
        print("❌ Failed to fix numpy conflict")
        return False
    
    print()
    
    # Install core dependencies
    if not install_core_dependencies():
        print("❌ Failed to install core dependencies")
        return False
    
    print()
    
    # Install optional dependencies
    install_optional_dependencies()
    
    print()
    
    # Create directories
    create_directories()
    
    print()
    
    # Test imports
    if not test_imports():
        print("❌ Some modules failed to import")
        return False
    
    print()
    print("🎉 Dependency fix completed successfully!")
    print()
    print("📋 Next steps:")
    print("   1. Run: python quick_test.py")
    print("   2. If tests pass: python advanced_api.py")
    print("   3. Or use: start_advanced_system_fixed.bat")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
