#!/usr/bin/env python3
"""
Advanced Cybersecurity Detection System API Server
Integrates network collection, ML analysis, and real-time visualization
"""

import os
import sys
import time
import json
import asyncio
import socket
import threading
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any
import logging

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

# FastAPI imports
try:
    from fastapi import FastAPI, HTTPException, BackgroundTasks, WebSocket, WebSocketDisconnect
    from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
    from fastapi.staticfiles import StaticFiles
    from fastapi.middleware.cors import CORSMiddleware
    from pydantic import BaseModel, Field
    import uvicorn
    FASTAPI_AVAILABLE = True
except ImportError:
    FASTAPI_AVAILABLE = False
    print("⚠️ FastAPI not available. Install with: pip install fastapi uvicorn")

# Import our advanced components
try:
    from advanced_network_collector import AdvancedNetworkCollector
    from advanced_ml_engine import AdvancedMLEngine
    from advanced_visualization import AdvancedVisualizationEngine
    COMPONENTS_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ Some components not available: {e}")
    COMPONENTS_AVAILABLE = False

# System monitoring
try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False
    print("⚠️ psutil not available. Install with: pip install psutil")

# Data models
class NetworkCaptureRequest(BaseModel):
    interface: Optional[str] = None
    duration: int = Field(60, ge=10, le=3600)
    packet_limit: int = Field(10000, ge=1000, le=100000)

class PredictionRequest(BaseModel):
    src_ip: str
    dst_ip: str
    protocol: str
    src_port: Optional[int] = None
    dst_port: Optional[int] = None
    length: Optional[int] = None
    timestamp: Optional[str] = None

class ModelTrainingRequest(BaseModel):
    model_names: List[str] = ["random_forest", "xgboost", "lightgbm"]
    sample_size: int = Field(1000, ge=100, le=10000)

class AdvancedCybersecurityAPI:
    """
    Advanced API server for cybersecurity detection system.
    """
    
    def __init__(self):
        """Initialize the API server."""
        self.setup_logging()
        
        # Initialize components
        self.network_collector = None
        self.ml_engine = None
        self.viz_engine = None
        
        # System state
        self.system_status = {
            'started_at': datetime.now().isoformat(),
            'status': 'initializing',
            'active_captures': 0,
            'total_predictions': 0,
            'total_attacks_detected': 0
        }
        
        # Performance tracking
        self.performance_metrics = {
            'api_requests': 0,
            'avg_response_time': 0.0,
            'last_updated': datetime.now().isoformat()
        }
        
        # WebSocket connections for real-time updates
        self.active_connections: List[WebSocket] = []
        
        # Background tasks
        self.background_tasks = {}
        
        self.logger.info("Advanced Cybersecurity API initialized")
    
    def setup_logging(self):
        """Setup logging configuration."""
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_dir / "advanced_api.log"),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    async def initialize_components(self):
        """Initialize all system components."""
        try:
            if COMPONENTS_AVAILABLE:
                # Initialize network collector
                self.network_collector = AdvancedNetworkCollector()
                self.logger.info("✅ Network collector initialized")
                
                # Initialize ML engine
                self.ml_engine = AdvancedMLEngine()
                self.logger.info("✅ ML engine initialized")
                
                # Initialize visualization engine
                self.viz_engine = AdvancedVisualizationEngine()
                self.viz_engine.start_real_time_updates()
                self.logger.info("✅ Visualization engine initialized")
                
                self.system_status['status'] = 'ready'
                self.logger.info("🎉 All components initialized successfully")
            else:
                self.system_status['status'] = 'components_missing'
                self.logger.warning("⚠️ Some components are missing")
                
        except Exception as e:
            self.system_status['status'] = 'initialization_failed'
            self.logger.error(f"❌ Component initialization failed: {e}")
    
    async def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status."""
        try:
            # Basic system info
            status = self.system_status.copy()
            
            # Component status
            status['components'] = {
                'network_collector': self.network_collector is not None,
                'ml_engine': self.ml_engine is not None,
                'viz_engine': self.viz_engine is not None
            }
            
            # System metrics
            if PSUTIL_AVAILABLE:
                status['system_metrics'] = {
                    'cpu_usage': psutil.cpu_percent(interval=1),
                    'memory_usage': psutil.virtual_memory().percent,
                    'disk_usage': psutil.disk_usage('/').percent,
                    'network_io': self._get_network_io()
                }
            
            # Performance metrics
            status['performance'] = self.performance_metrics.copy()
            
            # Active captures
            if self.network_collector:
                collector_stats = self.network_collector.get_statistics()
                status['network_stats'] = {
                    'total_packets': collector_stats.get('total_packets', 0),
                    'total_bytes': collector_stats.get('total_bytes', 0),
                    'flow_count': collector_stats.get('flow_count', 0),
                    'active_interface': collector_stats.get('active_interface', 'none')
                }
            
            # ML engine status
            if self.ml_engine:
                ml_performance = self.ml_engine.get_model_performance()
                status['ml_status'] = {
                    'total_models': ml_performance.get('total_models', 0),
                    'available_models': ml_performance.get('available_models', []),
                    'average_accuracy': ml_performance.get('average_accuracy', 0.0)
                }
            
            # Visualization status
            if self.viz_engine:
                viz_data = self.viz_engine.get_chart_data()
                status['visualization'] = {
                    'active_charts': viz_data.get('active_charts', []),
                    'total_charts': viz_data.get('total_charts', 0),
                    'running': viz_data.get('running', False)
                }
            
            status['last_updated'] = datetime.now().isoformat()
            return status
            
        except Exception as e:
            self.logger.error(f"Error getting system status: {e}")
            return {
                'error': str(e),
                'status': 'error',
                'last_updated': datetime.now().isoformat()
            }
    
    def _get_network_io(self) -> Dict[str, float]:
        """Get network I/O statistics."""
        try:
            net_io = psutil.net_io_counters()
            return {
                'bytes_sent': net_io.bytes_sent / (1024 * 1024),  # MB
                'bytes_recv': net_io.bytes_recv / (1024 * 1024),  # MB
                'packets_sent': net_io.packets_sent,
                'packets_recv': net_io.packets_recv
            }
        except:
            return {'bytes_sent': 0, 'bytes_recv': 0, 'packets_sent': 0, 'packets_recv': 0}
    
    async def start_network_capture(self, request: NetworkCaptureRequest) -> Dict[str, Any]:
        """Start network traffic capture."""
        try:
            if not self.network_collector:
                raise HTTPException(status_code=500, detail="Network collector not available")
            
            # Select interface if specified
            if request.interface:
                if not self.network_collector.select_interface(request.interface):
                    raise HTTPException(status_code=400, detail=f"Interface {request.interface} not available")
            
            # Start capture
            if self.network_collector.start_capture(duration=request.duration):
                self.system_status['active_captures'] += 1
                
                # Start background task to monitor capture
                asyncio.create_task(self._monitor_capture(request.duration))
                
                return {
                    'status': 'success',
                    'message': f'Network capture started on interface {self.network_collector.active_interface}',
                    'duration': request.duration,
                    'interface': self.network_collector.active_interface,
                    'started_at': datetime.now().isoformat()
                }
            else:
                raise HTTPException(status_code=500, detail="Failed to start network capture")
                
        except Exception as e:
            self.logger.error(f"Error starting network capture: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    async def _monitor_capture(self, duration: int):
        """Monitor network capture progress."""
        try:
            start_time = time.time()
            
            while time.time() - start_time < duration:
                await asyncio.sleep(2)
                
                if self.network_collector:
                    stats = self.network_collector.get_statistics()
                    
                    # Send real-time updates to connected clients
                    await self._broadcast_update({
                        'type': 'capture_progress',
                        'data': {
                            'elapsed': time.time() - start_time,
                            'total_packets': stats.get('total_packets', 0),
                            'flow_count': stats.get('flow_count', 0),
                            'capture_rate': stats.get('performance_metrics', {}).get('capture_rate', 0)
                        }
                    })
            
            # Capture completed
            if self.network_collector:
                self.network_collector.stop_capture()
                self.system_status['active_captures'] -= 1
                
                # Get final statistics
                final_stats = self.network_collector.get_statistics()
                
                # Send completion notification
                await self._broadcast_update({
                    'type': 'capture_completed',
                    'data': {
                        'total_packets': final_stats.get('total_packets', 0),
                        'total_bytes': final_stats.get('total_bytes', 0),
                        'flow_count': final_stats.get('flow_count', 0),
                        'duration': duration
                    }
                })
                
                # Add data to visualization engine
                if self.viz_engine:
                    # Add network traffic data
                    flows = self.network_collector.get_flow_data()
                    for flow in flows:
                        self.viz_engine.add_data(flow, 'network_traffic_flow')
                
                self.logger.info(f"Network capture completed: {final_stats.get('total_packets', 0)} packets")
                
        except Exception as e:
            self.logger.error(f"Error monitoring capture: {e}")
            if self.network_collector:
                self.network_collector.stop_capture()
                self.system_status['active_captures'] -= 1
    
    async def analyze_traffic(self, request: List[PredictionRequest]) -> Dict[str, Any]:
        """Analyze network traffic for security threats."""
        try:
            if not self.ml_engine:
                raise HTTPException(status_code=500, detail="ML engine not available")
            
            start_time = time.time()
            
            # Convert to DataFrame
            import pandas as pd
            df = pd.DataFrame([req.dict() for req in request])
            
            # Make predictions
            prediction_result = self.ml_engine.predict(df)
            
            # Calculate threat scores
            threat_analysis = self._analyze_threats(prediction_result, df)
            
            # Update performance metrics
            response_time = time.time() - start_time
            self._update_performance_metrics(response_time)
            
            # Add to visualization if available
            if self.viz_engine:
                for i, req in enumerate(request):
                    threat_data = {
                        'src_ip': req.src_ip,
                        'dst_ip': req.dst_ip,
                        'threat_score': threat_analysis['threat_scores'][i],
                        'threat_level': threat_analysis['threat_levels'][i],
                        'prediction': prediction_result['predictions'][i] if 'predictions' in prediction_result else 0
                    }
                    self.viz_engine.add_data(threat_data, 'attack_distribution')
            
            return {
                'status': 'success',
                'predictions': prediction_result.get('predictions', []),
                'threat_analysis': threat_analysis,
                'processing_time': response_time,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error analyzing traffic: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    def _analyze_threats(self, prediction_result: Dict[str, Any], data: pd.DataFrame) -> Dict[str, Any]:
        """Analyze predictions to determine threat levels."""
        try:
            predictions = prediction_result.get('predictions', [])
            probabilities = prediction_result.get('probabilities', [])
            
            threat_scores = []
            threat_levels = []
            
            for i, pred in enumerate(pred):
                # Calculate threat score based on prediction and confidence
                if probabilities and i < len(probabilities):
                    confidence = max(probabilities[i]) if probabilities[i] else 0.5
                else:
                    confidence = 0.8
                
                # Threat score: prediction * confidence
                threat_score = pred * confidence
                threat_scores.append(threat_score)
                
                # Determine threat level
                if threat_score >= 0.8:
                    threat_level = 'high'
                elif threat_score >= 0.5:
                    threat_level = 'medium'
                else:
                    threat_level = 'low'
                
                threat_levels.append(threat_level)
            
            # Count threats
            high_threats = sum(1 for level in threat_levels if level == 'high')
            medium_threats = sum(1 for level in threat_levels if level == 'medium')
            low_threats = sum(1 for level in threat_levels if level == 'low')
            
            # Update system status
            self.system_status['total_predictions'] += len(predictions)
            self.system_status['total_attacks_detected'] += sum(predictions)
            
            return {
                'threat_scores': threat_scores,
                'threat_levels': threat_levels,
                'threat_summary': {
                    'high': high_threats,
                    'medium': medium_threats,
                    'low': low_threats,
                    'total': len(predictions)
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error analyzing threats: {e}")
            return {
                'threat_scores': [0.0] * len(predictions),
                'threat_levels': ['low'] * len(predictions),
                'threat_summary': {'high': 0, 'medium': 0, 'low': 0, 'total': 0}
            }
    
    async def train_models(self, request: ModelTrainingRequest) -> Dict[str, Any]:
        """Train machine learning models."""
        try:
            if not self.ml_engine:
                raise HTTPException(status_code=500, detail="ML engine not available")
            
            # Generate training data
            training_data = await self._generate_training_data(request.sample_size)
            
            # Train models
            training_results = self.ml_engine.train_models(
                training_data['X'], 
                training_data['y'], 
                request.model_names
            )
            
            # Save models
            saved_files = self.ml_engine.save_models()
            
            # Add training results to visualization
            if self.viz_engine:
                for model_name, result in training_results.items():
                    if 'error' not in result:
                        viz_data = {
                            'model_name': model_name,
                            'accuracy': result.get('accuracy', 0),
                            'f1_score': result.get('f1_score', 0),
                            'training_time': result.get('training_time', 0)
                        }
                        self.viz_engine.add_data(viz_data, 'model_performance')
            
            return {
                'status': 'success',
                'training_results': training_results,
                'saved_files': saved_files,
                'message': f'Models trained successfully: {len(training_results)} models'
            }
            
        except Exception as e:
            self.logger.error(f"Error training models: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    async def _generate_training_data(self, sample_size: int) -> Dict[str, Any]:
        """Generate synthetic training data."""
        try:
            import numpy as np
            import pandas as pd
            
            # Generate synthetic cybersecurity data
            np.random.seed(42)
            
            # Features
            src_ips = [f'192.168.1.{np.random.randint(1, 255)}' for _ in range(sample_size)]
            dst_ips = [f'10.0.0.{np.random.randint(1, 255)}' for _ in range(sample_size)]
            protocols = np.random.choice(['TCP', 'UDP', 'ICMP'], sample_size)
            src_ports = np.random.randint(1, 65535, sample_size)
            dst_ports = np.random.randint(1, 65535, sample_size)
            lengths = np.random.randint(64, 1500, sample_size)
            
            # Create DataFrame
            X = pd.DataFrame({
                'src_ip': src_ips,
                'dst_ip': dst_ips,
                'protocol': protocols,
                'src_port': src_ports,
                'dst_port': dst_ports,
                'length': lengths
            })
            
            # Generate labels (0: normal, 1: attack)
            # Simple rule: certain port ranges and protocols are more likely to be attacks
            y = np.zeros(sample_size)
            
            # Mark suspicious patterns as attacks
            attack_indices = (
                (dst_ports < 1024) &  # Well-known ports
                (protocols == 'TCP') &  # TCP protocol
                (lengths > 1000)  # Large packets
            )
            y[attack_indices] = 1
            
            # Add some random attacks
            random_attacks = np.random.choice(sample_size, size=sample_size//10, replace=False)
            y[random_attacks] = 1
            
            return {'X': X, 'y': y}
            
        except Exception as e:
            self.logger.error(f"Error generating training data: {e}")
            raise
    
    async def get_network_interfaces(self) -> Dict[str, Any]:
        """Get available network interfaces."""
        try:
            if not self.network_collector:
                raise HTTPException(status_code=500, detail="Network collector not available")
            
            interfaces = self.network_collector.interfaces
            return {
                'status': 'success',
                'interfaces': interfaces,
                'count': len(interfaces)
            }
            
        except Exception as e:
            self.logger.error(f"Error getting network interfaces: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    async def get_network_statistics(self) -> Dict[str, Any]:
        """Get current network statistics."""
        try:
            if not self.network_collector:
                raise HTTPException(status_code=500, detail="Network collector not available")
            
            stats = self.network_collector.get_statistics()
            flows = self.network_collector.get_flow_data()
            
            return {
                'status': 'success',
                'statistics': stats,
                'flows': flows[:100],  # Limit to 100 flows
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error getting network statistics: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    async def get_visualization_data(self) -> Dict[str, Any]:
        """Get visualization data."""
        try:
            if not self.viz_engine:
                raise HTTPException(status_code=500, detail="Visualization engine not available")
            
            chart_data = self.viz_engine.get_chart_data()
            return {
                'status': 'success',
                'chart_data': chart_data,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error getting visualization data: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    async def _broadcast_update(self, message: Dict[str, Any]):
        """Broadcast message to all connected WebSocket clients."""
        if not self.active_connections:
            return
        
        # Remove disconnected clients
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_text(json.dumps(message))
            except:
                disconnected.append(connection)
        
        # Remove disconnected clients
        for conn in disconnected:
            self.active_connections.remove(conn)
    
    def _update_performance_metrics(self, response_time: float):
        """Update API performance metrics."""
        self.performance_metrics['api_requests'] += 1
        
        # Update average response time
        current_avg = self.performance_metrics['avg_response_time']
        request_count = self.performance_metrics['api_requests']
        
        if request_count == 1:
            self.performance_metrics['avg_response_time'] = response_time
        else:
            self.performance_metrics['avg_response_time'] = (
                (current_avg * (request_count - 1) + response_time) / request_count
            )
        
        self.performance_metrics['last_updated'] = datetime.now().isoformat()
    
    async def cleanup(self):
        """Cleanup resources."""
        try:
            if self.network_collector:
                self.network_collector.stop_capture()
            
            if self.viz_engine:
                self.viz_engine.cleanup()
            
            if self.ml_engine:
                self.ml_engine.cleanup()
                
            self.logger.info("Cleanup completed")
            
        except Exception as e:
            self.logger.error(f"Error during cleanup: {e}")

# Create FastAPI app
if FASTAPI_AVAILABLE:
    app = FastAPI(
        title="Advanced Cybersecurity Detection System",
        description="Real-time network traffic analysis with advanced ML algorithms",
        version="2.0.0"
    )
    
    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Create API instance
    api = AdvancedCybersecurityAPI()
    
    # Mount static files
    BASE_DIR = Path(__file__).parent.resolve()
    WEB_UI_FILE = BASE_DIR / "advanced_web_interface.html"
    PLOTS_DIR = BASE_DIR / "charts"
    
    if PLOTS_DIR.exists():
        app.mount("/charts", StaticFiles(directory=str(PLOTS_DIR)), name="charts")
    
    # Startup event
    @app.on_event("startup")
    async def startup_event():
        await api.initialize_components()
    
    # Shutdown event
    @app.on_event("shutdown")
    async def shutdown_event():
        await api.cleanup()
    
    # Root endpoint
    @app.get("/", response_class=HTMLResponse)
    async def root():
        if WEB_UI_FILE.exists():
            with open(WEB_UI_FILE, 'r', encoding='utf-8') as f:
                return HTMLResponse(content=f.read())
        else:
            return HTMLResponse(content="<h1>Advanced Cybersecurity Detection System</h1><p>Web interface not found</p>")
    
    # Health check
    @app.get("/health")
    async def health_check():
        return {"status": "healthy", "timestamp": datetime.now().isoformat()}
    
    # System status
    @app.get("/status")
    async def get_status():
        return await api.get_system_status()
    
    # Network interfaces
    @app.get("/interfaces")
    async def get_interfaces():
        return await api.get_network_interfaces()
    
    # Start network capture
    @app.post("/capture/start")
    async def start_capture(request: NetworkCaptureRequest):
        return await api.start_network_capture(request)
    
    # Network statistics
    @app.get("/network/stats")
    async def get_network_stats():
        return await api.get_network_statistics()
    
    # Analyze traffic
    @app.post("/analyze")
    async def analyze_traffic(request: List[PredictionRequest]):
        return await api.analyze_traffic(request)
    
    # Train models
    @app.post("/models/train")
    async def train_models(request: ModelTrainingRequest):
        return await api.train_models(request)
    
    # Visualization data
    @app.get("/visualization")
    async def get_viz_data():
        return await api.get_visualization_data()
    
    # WebSocket endpoint for real-time updates
    @app.websocket("/ws")
    async def websocket_endpoint(websocket: WebSocket):
        await websocket.accept()
        api.active_connections.append(websocket)
        
        try:
            while True:
                # Keep connection alive
                await websocket.receive_text()
        except WebSocketDisconnect:
            api.active_connections.remove(websocket)
    
    # Performance metrics
    @app.get("/performance")
    async def get_performance():
        return api.performance_metrics

def find_available_port(start_port: int = 8000, max_attempts: int = 10) -> int:
    """Find an available port starting from start_port."""
    for attempt in range(max_attempts):
        port = start_port + attempt
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.bind(('localhost', port))
                sock.close()
                return port
        except OSError as e:
            if e.winerror == 10048 or e.errno == 48:  # Address already in use
                print(f"⚠️  Port {port} is already in use, trying next port...")
            else:
                print(f"⚠️  Error checking port {port}: {e}")
            continue
    
    print(f"❌ Could not find available port after {max_attempts} attempts")
    return start_port

def main():
    """Main function to run the API server."""
    if not FASTAPI_AVAILABLE:
        print("❌ FastAPI is required to run the server")
        print("Install with: pip install fastapi uvicorn")
        return
    
    print("🚀 Advanced Cybersecurity Detection System API Server")
    print("=" * 60)
    
    # Find available port
    base_port = 8000
    available_port = find_available_port(base_port)
    
    if available_port != base_port:
        print(f"🎯 Using port {available_port} (port {base_port} was busy)")
    else:
        print(f"🎯 Using port {available_port}")
    
    print(f"\n📡 Server will be available at: http://localhost:{available_port}")
    print(f"🌐 Web Interface: http://localhost:{available_port}/")
    print(f"📊 API Documentation: http://localhost:{available_port}/docs")
    print(f"🔌 WebSocket: ws://localhost:{available_port}/ws")
    
    print("\n⏳ Starting server...")
    
    try:
        uvicorn.run(
            "advanced_api:app",
            host="0.0.0.0",
            port=available_port,
            reload=False,
            log_level="info"
        )
    except OSError as e:
        if e.winerror == 10048 or e.errno == 48:
            print(f"❌ Port {available_port} is now busy. Try running again.")
        else:
            print(f"❌ Unexpected error: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
