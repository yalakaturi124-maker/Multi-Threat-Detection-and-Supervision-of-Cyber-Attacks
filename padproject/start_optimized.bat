@echo off
echo ========================================
echo Cybersecurity Attack Detection System
echo ========================================
echo.

echo [1/4] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ and try again
    pause
    exit /b 1
)
echo ✓ Python found

echo.
echo [2/4] Installing/updating dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo WARNING: Some dependencies failed to install
    echo Continuing anyway...
)

echo.
echo [3/4] Quick training with optimized settings...
echo This will create models optimized for fast web interface performance
python quick_train.py
if errorlevel 1 (
    echo ERROR: Training failed. Check the error messages above.
    pause
    exit /b 1
)

echo.
echo [4/4] Starting optimized API server...
echo.
echo 🚀 Starting FastAPI server with performance optimizations...
echo 📊 Performance monitoring enabled
echo ⏱️  Timeout protection: 10 seconds
echo 💾 Model caching enabled
echo.
echo 🌐 Web interface will be available at: http://localhost:8000
echo 📖 API documentation: http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo.

python api.py

pause
