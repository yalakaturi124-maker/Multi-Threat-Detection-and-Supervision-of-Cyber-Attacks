# 🔧 Advanced Cybersecurity Detection System - Troubleshooting Guide

## 🚨 **Immediate Issues & Solutions**

### **1. Numpy Version Conflict (Most Common)**
**Problem**: `numba 0.61.2 requires numpy<2.3,>=1.24, but you have numpy 2.3.2`

**Solution**: Run the dependency fix script:
```bash
python fix_dependencies.py
```

**Alternative**: Manual fix:
```bash
pip uninstall numpy -y
pip install "numpy>=1.24.0,<2.0.0"
```

### **2. Port Already in Use**
**Problem**: `[WinError 10048] socket binding error`

**Solution**: The system automatically finds available ports. Check the console output for the actual port used.

**Manual fix**:
```bash
# Find available port
netstat -an | findstr :800
# Kill process using port 8000
taskkill /F /PID <PID>
```

### **3. Dependencies Missing**
**Problem**: `ModuleNotFoundError: No module named 'fastapi'`

**Solution**: Install dependencies:
```bash
pip install -r advanced_requirements_fixed.txt
```

## 🔍 **Step-by-Step Troubleshooting**

### **Step 1: Check Python Environment**
```bash
python --version
pip --version
```

**Requirements**:
- Python 3.8+ (3.9+ recommended)
- pip 21.0+

### **Step 2: Fix Dependencies**
```bash
# Run the automated fix script
python fix_dependencies.py

# Or manually fix numpy conflict
pip uninstall numpy -y
pip install "numpy>=1.24.0,<2.0.0"
```

### **Step 3: Install Dependencies**
```bash
# Use the fixed requirements file
pip install -r advanced_requirements_fixed.txt
```

### **Step 4: Test Components**
```bash
# Quick test
python quick_test.py

# Individual component tests
python advanced_network_collector.py --test
python advanced_ml_engine.py --test
python advanced_visualization.py --test
```

### **Step 5: Start the System**
```bash
# Start API server
python advanced_api.py

# Or use the fixed startup script
start_advanced_system_fixed.bat
```

## 🐛 **Common Error Messages & Solutions**

### **Import Errors**

#### **`ModuleNotFoundError: No module named 'numpy'`**
```bash
pip install "numpy>=1.24.0,<2.0.0"
```

#### **`ModuleNotFoundError: No module named 'fastapi'`**
```bash
pip install "fastapi>=0.100.0,<1.0.0"
```

#### **`ModuleNotFoundError: No module named 'scapy'`**
```bash
pip install scapy>=2.5.0
```

### **Version Conflicts**

#### **`numpy version conflict`**
```bash
pip uninstall numpy -y
pip install "numpy>=1.24.0,<2.0.0"
```

#### **`scikit-learn version conflict`**
```bash
pip install "scikit-learn>=1.3.0,<2.0.0"
```

### **Permission Errors**

#### **`Permission denied` (Windows)**
- Run Command Prompt as Administrator
- Or use: `pip install --user package_name`

#### **`Access denied` (Linux/Mac)**
```bash
sudo pip install package_name
# Or
pip install --user package_name
```

### **Network Errors**

#### **`Connection refused`**
- Check if the API server is running
- Verify the correct port is being used
- Check firewall settings

#### **`Port already in use`**
- The system automatically finds available ports
- Check console output for the actual port
- Or manually kill the process using the port

## 🧪 **Testing & Validation**

### **Component Testing**
```bash
# Test network collector
python advanced_network_collector.py --test

# Test ML engine
python advanced_ml_engine.py --test

# Test visualization engine
python advanced_visualization.py --test

# Test API server
python advanced_api.py --test
```

### **System Health Check**
```bash
# Quick system test
python quick_test.py

# Comprehensive test
python test_advanced_system.py
```

### **API Testing**
```bash
# Test if server is running
curl http://localhost:8000/health

# Test status endpoint
curl http://localhost:8000/status
```

## 🔧 **Advanced Troubleshooting**

### **Virtual Environment Issues**
```bash
# Create new virtual environment
python -m venv cybersecurity_env

# Activate (Windows)
cybersecurity_env\Scripts\activate

# Activate (Linux/Mac)
source cybersecurity_env/bin/activate

# Install dependencies
pip install -r advanced_requirements_fixed.txt
```

### **GPU/ML Library Issues**
```bash
# Install CPU-only versions
pip install "tensorflow-cpu>=2.13.0"

# Or skip GPU libraries
pip install "scikit-learn>=1.3.0,<2.0.0"
pip install "xgboost>=1.7.0,<2.0.0"
```

### **Network Interface Issues**
```bash
# Run as administrator for raw packet capture
# Check Windows Defender Firewall settings
# Ensure network interface is active
```

## 📋 **Troubleshooting Checklist**

- [ ] Python 3.8+ installed
- [ ] pip updated to latest version
- [ ] Numpy version conflict resolved
- [ ] Dependencies installed successfully
- [ ] All components tested individually
- [ ] System starts without errors
- [ ] Web interface accessible
- [ ] Network capture working
- [ ] ML models training successfully

## 🆘 **Getting Help**

### **1. Check Logs**
Look in the `logs/` directory for detailed error messages.

### **2. Run Tests**
Use the test scripts to identify specific issues:
```bash
python quick_test.py
python test_advanced_system.py
```

### **3. Check System Status**
Use the web interface or API endpoints to check system health.

### **4. Common Solutions**
- **Dependency conflicts**: Run `python fix_dependencies.py`
- **Port issues**: System auto-detects available ports
- **Import errors**: Check Python version and install missing packages
- **Permission errors**: Run as administrator or use `--user` flag

## 🎯 **Quick Fix Commands**

```bash
# Fix everything automatically
python fix_dependencies.py

# Start the system
start_advanced_system_fixed.bat

# Test the system
python quick_test.py

# Start manually
python advanced_api.py
```

## 🚀 **Success Indicators**

- ✅ All dependencies installed without conflicts
- ✅ Component tests pass
- ✅ API server starts successfully
- ✅ Web interface accessible
- ✅ Network capture working
- ✅ ML models training
- ✅ Real-time visualizations active

---

**💡 Pro Tip**: If you encounter issues, start with `python fix_dependencies.py` - it automatically resolves most common problems!
