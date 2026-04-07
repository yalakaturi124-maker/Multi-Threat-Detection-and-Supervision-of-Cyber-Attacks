@echo off
echo ========================================
echo Advanced Cybersecurity Detection System
echo ========================================
echo.

echo [1/5] Checking Python environment...
python --version
echo.

echo [2/5] Resolving dependency conflicts...
echo Downgrading numpy to compatible version...
pip install "numpy>=1.24.0,<2.0.0" --force-reinstall
echo.

echo [3/5] Installing advanced dependencies...
pip install -r advanced_requirements_fixed.txt
echo.

echo [4/5] Creating necessary directories...
if not exist "logs" mkdir logs
if not exist "charts" mkdir charts
if not exist "saved_models" mkdir saved_models
if not exist "data" mkdir data
echo.

echo [5/5] Testing system components...
echo Testing Network Collector...
python advanced_network_collector.py --test
echo.
echo Testing ML Engine...
python advanced_ml_engine.py --test
echo.
echo Testing Visualization Engine...
python advanced_visualization.py --test

echo.
echo [6/6] Starting Advanced API Server...
echo.
echo 🚀 Starting Advanced Cybersecurity Detection System...
echo 📡 The system will automatically find an available port
echo 🌐 Web Interface will be available at the displayed URL
echo 📊 Real-time charts and network analysis will be active
echo.
echo Press Ctrl+C to stop the server
echo.

python advanced_api.py

pause
