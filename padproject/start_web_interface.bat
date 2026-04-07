@echo off
echo ========================================
echo    Cybersecurity Attack Detection
echo         Web Interface Starter
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.7+ and try again
    pause
    exit /b 1
)

echo Python found! Starting web interface...
echo.

REM Change to the correct directory
cd /d "%~dp0"

REM Check if required files exist
if not exist "web_interface.html" (
    echo ERROR: web_interface.html not found!
    echo Please ensure you're in the correct directory
    pause
    exit /b 1
)

if not exist "web_server.py" (
    echo ERROR: web_server.py not found!
    echo Please ensure you're in the correct directory
    pause
    exit /b 1
)

echo Starting web server on port 8080...
echo.
echo The web interface will open automatically in your browser
echo If it doesn't, manually go to: http://localhost:8080/web_interface.html
echo.
echo Press Ctrl+C to stop the server
echo.

REM Start the web server
python web_server.py

echo.
echo Web server stopped.
pause
