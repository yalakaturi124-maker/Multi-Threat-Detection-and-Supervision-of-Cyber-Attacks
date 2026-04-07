@echo off
echo ========================================
echo Advanced Cybersecurity Detection System
echo ========================================
echo.

echo [1/4] Installing advanced dependencies...
pip install -r advanced_requirements.txt

echo.
echo [2/4] Creating necessary directories...
if not exist "logs" mkdir logs
if not exist "charts" mkdir charts
if not exist "saved_models" mkdir saved_models
if not exist "data" mkdir data

echo.
echo [3/4] Testing system components...
echo Testing Network Collector...
python advanced_network_collector.py --test
echo.
echo Testing ML Engine...
python advanced_ml_engine.py --test
echo.
echo Testing Visualization Engine...
python advanced_visualization.py --test

echo.
echo [4/4] Starting Advanced API Server...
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
