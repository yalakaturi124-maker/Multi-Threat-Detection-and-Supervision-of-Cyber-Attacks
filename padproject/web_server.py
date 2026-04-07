#!/usr/bin/env python3
"""
Simple web server to serve the Cybersecurity Attack Detection web interface.
This provides an alternative to the FastAPI backend for basic web access.
"""

import http.server
import socketserver
import webbrowser
import os
import sys
from pathlib import Path

class CustomHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    """Custom HTTP request handler with CORS support and better error handling."""
    
    def end_headers(self):
        # Add CORS headers for web interface
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()
    
    def do_OPTIONS(self):
        """Handle preflight CORS requests."""
        self.send_response(200)
        self.end_headers()
    
    def log_message(self, format, *args):
        """Custom logging to show requests."""
        print(f"[{self.log_date_time_string()}] {format % args}")

def start_web_server(port=8080, open_browser=True):
    """Start the web server and optionally open the browser."""
    
    # Get the directory where this script is located
    script_dir = Path(__file__).parent.absolute()
    os.chdir(script_dir)
    
    # Check if the HTML file exists
    html_file = script_dir / "web_interface.html"
    if not html_file.exists():
        print(f"Error: {html_file} not found!")
        print("Please ensure web_interface.html is in the same directory.")
        return False
    
    try:
        with socketserver.TCPServer(("", port), CustomHTTPRequestHandler) as httpd:
            print(f"🌐 Web server started at http://localhost:{port}")
            print(f"📁 Serving files from: {script_dir}")
            print(f"🔗 Open your browser and go to: http://localhost:{port}/web_interface.html")
            print("Press Ctrl+C to stop the server")
            
            if open_browser:
                # Wait a moment for server to start, then open browser
                import time
                time.sleep(1)
                webbrowser.open(f"http://localhost:{port}/web_interface.html")
            
            httpd.serve_forever()
            
    except OSError as e:
        if "Address already in use" in str(e):
            print(f"❌ Port {port} is already in use!")
            print(f"Try using a different port: python web_server.py --port {port + 1}")
        else:
            print(f"❌ Error starting server: {e}")
        return False
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
        return True
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def main():
    """Main function to handle command line arguments and start server."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Start the Cybersecurity Detection Web Interface')
    parser.add_argument('--port', type=int, default=8080, help='Port to run the server on (default: 8080)')
    parser.add_argument('--no-browser', action='store_true', help='Do not automatically open browser')
    
    args = parser.parse_args()
    
    print("🛡️ Cybersecurity Attack Detection - Web Interface")
    print("=" * 50)
    
    # Get the directory where this script is located
    script_dir = Path(__file__).parent.absolute()
    
    # Check if required files exist
    required_files = ['web_interface.html', 'api.py']
    missing_files = [f for f in required_files if not (script_dir / f).exists()]
    
    if missing_files:
        print(f"⚠️  Warning: Missing files: {', '.join(missing_files)}")
        print("Some features may not work properly.")
        print()
    
    # Start the server
    success = start_web_server(
        port=args.port, 
        open_browser=not args.no_browser
    )
    
    if success:
        print("✅ Server stopped successfully")
    else:
        print("❌ Server failed to start")
        sys.exit(1)

if __name__ == "__main__":
    main()
