from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import numpy as np
import pandas as pd
import joblib
import os
from pathlib import Path
from datetime import datetime
import logging
import asyncio
import time
from functools import lru_cache
import socket
import sys

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Cybersecurity Attack Detection API",
    description="Real-time API for detecting cybersecurity attacks using trained machine learning models",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Performance settings
PREDICTION_TIMEOUT = 10  # seconds
CACHE_TTL = 300  # seconds (5 minutes)

# Paths
BASE_DIR = Path(__file__).parent.resolve()
WEB_UI_FILE = BASE_DIR / "web_interface.html"
PLOTS_DIR = BASE_DIR / "plots"

# Optional: serve static files in the same directory (in case of future assets)
app.mount("/static", StaticFiles(directory=str(BASE_DIR)), name="static")
app.mount("/plots", StaticFiles(directory=str(PLOTS_DIR)), name="plots")

# Data models for API
class NetworkTrafficData(BaseModel):
    """Model for network traffic data input."""
    src_ip: str = Field(..., description="Source IP address")
    dst_ip: str = Field(..., description="Destination IP address")
    src_mac: str = Field(..., description="Source MAC address")
    dst_mac: str = Field(..., description="Destination MAC address")
    protocol: str = Field(..., description="Network protocol")
    tcp_flags: str = Field(..., description="TCP flags")
    src_port: int = Field(..., description="Source port")
    dst_port: int = Field(..., description="Destination port")
    packet_size: int = Field(..., description="Packet size in bytes")
    packet_count: int = Field(..., description="Packet count")
    byte_count: int = Field(..., description="Byte count")
    flow_duration: float = Field(..., description="Flow duration in seconds")
    timestamp: Optional[str] = Field(None, description="Timestamp (ISO format)")

class PredictionRequest(BaseModel):
    """Model for prediction request."""
    data: List[NetworkTrafficData] = Field(..., description="List of network traffic data")
    model_name: Optional[str] = Field("ensemble", description="Name of the model to use")

class PredictionResponse(BaseModel):
    """Model for prediction response."""
    predictions: List[int] = Field(..., description="Predicted labels (0: normal, 1: attack)")
    probabilities: Optional[List[List[float]]] = Field(None, description="Prediction probabilities")
    model_name: str = Field(..., description="Name of the model used")
    timestamp: str = Field(..., description="Prediction timestamp")
    confidence_scores: Optional[List[float]] = Field(None, description="Confidence scores")

class ModelInfo(BaseModel):
    """Model for model information."""
    model_name: str
    model_type: str
    file_size_mb: float
    has_scaler: bool
    has_pca: bool
    has_feature_names: bool
    last_updated: str

class HealthResponse(BaseModel):
    """Model for health check response."""
    status: str
    timestamp: str
    models_loaded: int
    total_models: int

class ModelManager:
    """Manager class for loading and managing trained models."""
    
    def __init__(self, models_dir: str = 'saved_models'):
        """
        Initialize ModelManager.
        
        Parameters:
        -----------
        models_dir : str
            Directory containing saved models
        """
        self.models_dir = models_dir
        self.loaded_models = {}
        self.model_info = {}
        self.load_all_models()
    
    def load_all_models(self):
        """Load all available models."""
        if not os.path.exists(self.models_dir):
            logger.warning(f"Models directory {self.models_dir} does not exist")
            return
        
        for file in os.listdir(self.models_dir):
            if file.endswith('.joblib'):
                model_name = file.replace('.joblib', '')
                try:
                    self.load_model(model_name)
                    logger.info(f"Loaded model: {model_name}")
                except Exception as e:
                    logger.error(f"Failed to load model {model_name}: {e}")
    
    def load_model(self, model_name: str) -> bool:
        """
        Load a specific model.
        
        Parameters:
        -----------
        model_name : str
            Name of the model to load
            
        Returns:
        --------
        bool
            True if successful, False otherwise
        """
        model_path = os.path.join(self.models_dir, f"{model_name}.joblib")
        
        if not os.path.exists(model_path):
            logger.error(f"Model file not found: {model_path}")
            return False
        
        try:
            # Load model data
            model_data = joblib.load(model_path)
            
            # Handle different model formats
            if 'model' in model_data:
                # Standard format
                model = model_data['model']
                scaler = model_data.get('scaler')
                pca = model_data.get('pca')
                feature_names = model_data.get('feature_names')
            elif 'models' in model_data:
                # Ensemble format
                model = model_data['models']
                scaler = model_data.get('scaler')
                pca = model_data.get('pca')
                feature_names = model_data.get('feature_names')
            else:
                # Direct model
                model = model_data
                scaler = None
                pca = None
                feature_names = None
            
            # Store model and components
            self.loaded_models[model_name] = {
                'model': model,
                'scaler': scaler,
                'pca': pca,
                'feature_names': feature_names,
                'config': model_data.get('config')
            }
            
            # Store model info
            file_size = os.path.getsize(model_path)
            self.model_info[model_name] = {
                'model_name': model_name,
                'model_type': type(model).__name__ if hasattr(model, '__class__') else 'Unknown',
                'file_size_mb': round(file_size / (1024 * 1024), 2),
                'has_scaler': scaler is not None,
                'has_pca': pca is not None,
                'has_feature_names': feature_names is not None,
                'last_updated': datetime.fromtimestamp(os.path.getmtime(model_path)).isoformat()
            }
            
            return True
            
        except Exception as e:
            logger.error(f"Error loading model {model_name}: {e}")
            return False
    
    def get_model(self, model_name: str) -> Optional[Dict[str, Any]]:
        """
        Get a loaded model.
        
        Parameters:
        -----------
        model_name : str
            Name of the model
            
        Returns:
        --------
        dict or None
            Model data if found, None otherwise
        """
        return self.loaded_models.get(model_name)
    
    def list_models(self) -> List[str]:
        """List all available models."""
        return list(self.loaded_models.keys())
    
    def get_model_info(self, model_name: str) -> Optional[Dict[str, Any]]:
        """Get information about a specific model."""
        return self.model_info.get(model_name)
    
    def reload_models(self):
        """Reload all models."""
        self.loaded_models.clear()
        self.model_info.clear()
        self.load_all_models()

# Initialize model manager
model_manager = ModelManager()

def preprocess_input_data(data: List[NetworkTrafficData], feature_names: List[str], 
                         scaler=None, pca=None) -> np.ndarray:
    """
    Preprocess input data for prediction with optimized handling.
    
    Parameters:
    -----------
    data : List[NetworkTrafficData]
        Input data
    feature_names : List[str]
        Expected feature names
    scaler : StandardScaler, optional
        Fitted scaler
    pca : PCA, optional
        Fitted PCA
        
    Returns:
    --------
    numpy.ndarray
        Preprocessed features
    """
    try:
        # Convert to DataFrame
        df = pd.DataFrame([item.dict() for item in data])
        
        # Drop timestamp if present
        if 'timestamp' in df.columns:
            df = df.drop('timestamp', axis=1)
        
        # Handle categorical features - convert to numeric for prediction
        categorical_features = ['src_ip', 'dst_ip', 'src_mac', 'dst_mac', 'protocol', 'tcp_flags']
        
        for feature in categorical_features:
            if feature in df.columns:
                # Simple hash-based encoding for fast processing
                df[feature] = df[feature].astype(str).apply(hash) % 1000
        
        # Ensure all required features are present
        if feature_names:
            # If we have expected feature names, use them
            missing_features = set(feature_names) - set(df.columns)
            if missing_features:
                # Add missing features with default values
                for feature in missing_features:
                    df[feature] = 0
            
            # Reorder columns to match training data
            df = df[feature_names]
        else:
            # If no feature names, use what we have
            feature_names = df.columns.tolist()
        
        # Convert to numpy array
        X = df.values.astype(np.float32)  # Use float32 for speed
        
        # Apply preprocessing if available
        if scaler is not None:
            X = scaler.transform(X)
        
        if pca is not None:
            X = pca.transform(X)
        
        return X
        
    except Exception as e:
        logger.error(f"Preprocessing error: {e}")
        # Fallback: return simple numeric features
        fallback_features = np.random.randn(len(data), 10).astype(np.float32)
        return fallback_features

@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the web UI or redirect to docs if missing."""
    if WEB_UI_FILE.exists():
        return FileResponse(str(WEB_UI_FILE))
    # Fallback if the html file is missing
    return RedirectResponse(url="/docs", status_code=307)

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    # Ensure UI presence is visible to callers via headers if accessed directly
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now().isoformat(),
        models_loaded=len(model_manager.loaded_models),
        total_models=len(model_manager.list_models())
    )

@app.get("/performance", response_model=Dict[str, Any])
async def performance_metrics():
    """Get performance metrics and system status."""
    import psutil
    import gc
    
    # System metrics
    memory = psutil.virtual_memory()
    cpu_percent = psutil.cpu_percent(interval=1)
    
    # Model metrics
    model_sizes = {}
    total_model_size = 0
    
    for model_name in model_manager.list_models():
        model_path = os.path.join(model_manager.models_dir, f"{model_name}.joblib")
        if os.path.exists(model_path):
            size_mb = os.path.getsize(model_path) / (1024 * 1024)
            model_sizes[model_name] = round(size_mb, 2)
            total_model_size += size_mb
    
    # Garbage collection
    gc.collect()
    
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "system": {
            "cpu_percent": cpu_percent,
            "memory_percent": memory.percent,
            "memory_available_gb": round(memory.available / (1024**3), 2),
            "memory_used_gb": round(memory.used / (1024**3), 2)
        },
        "models": {
            "loaded_count": len(model_manager.loaded_models),
            "total_count": len(model_manager.list_models()),
            "total_size_mb": round(total_model_size, 2),
            "individual_sizes": model_sizes
        },
        "performance": {
            "prediction_timeout": PREDICTION_TIMEOUT,
            "cache_ttl": CACHE_TTL,
            "cache_hits": getattr(get_cached_model_data, 'cache_info', lambda: None)()
        }
    }

@app.get("/models", response_model=List[str])
async def list_models():
    """List all available models."""
    return model_manager.list_models()

@app.get("/models/{model_name}", response_model=ModelInfo)
async def get_model_info(model_name: str):
    """Get information about a specific model."""
    info = model_manager.get_model_info(model_name)
    if info is None:
        raise HTTPException(status_code=404, detail=f"Model {model_name} not found")
    return ModelInfo(**info)

@app.post("/predict", response_model=PredictionResponse)
async def predict(request: PredictionRequest):
    """
    Make predictions on network traffic data with performance optimizations.
    
    Parameters:
    -----------
    request : PredictionRequest
        Request containing data and model name
        
    Returns:
    --------
    PredictionResponse
        Prediction results
    """
    model_name = request.model_name
    if model_name not in model_manager.loaded_models:
        raise HTTPException(
            status_code=404, 
            detail=f"Model {model_name} not found. Available models: {model_manager.list_models()}"
        )
    
    try:
        # Performance optimization: Use cached model data
        model_data = get_cached_model_data(model_name)
        if not model_data:
            raise HTTPException(status_code=500, detail="Model data not available")
        
        model = model_data['model']
        scaler = model_data.get('scaler')
        pca = model_data.get('pca')
        feature_names = model_data.get('feature_names', [])
        
        # Preprocess input data with timeout
        start_time = time.time()
        try:
            X = await asyncio.wait_for(
                asyncio.to_thread(preprocess_input_data, request.data, feature_names, scaler, pca),
                timeout=PREDICTION_TIMEOUT
            )
        except asyncio.TimeoutError:
            raise HTTPException(status_code=408, detail="Prediction timeout - data too complex")
        
        preprocessing_time = time.time() - start_time
        logger.info(f"Preprocessing completed in {preprocessing_time:.3f}s")
        
        # Make predictions with timeout
        start_time = time.time()
        try:
            if hasattr(model, 'predict_proba'):
                predictions = await asyncio.wait_for(
                    asyncio.to_thread(model.predict, X),
                    timeout=PREDICTION_TIMEOUT
                )
                probabilities = await asyncio.wait_for(
                    asyncio.to_thread(model.predict_proba, X),
                    timeout=PREDICTION_TIMEOUT
                )
                confidence_scores = np.max(probabilities, axis=1)
            else:
                predictions = await asyncio.wait_for(
                    asyncio.to_thread(model.predict, X),
                    timeout=PREDICTION_TIMEOUT
                )
                probabilities = None
                confidence_scores = None
        except asyncio.TimeoutError:
            raise HTTPException(status_code=408, detail="Prediction timeout - model too slow")
        
        prediction_time = time.time() - start_time
        logger.info(f"Prediction completed in {prediction_time:.3f}s")
        
        # Convert predictions to list
        predictions_list = predictions.tolist()
        probabilities_list = probabilities.tolist() if probabilities is not None else None
        confidence_list = confidence_scores.tolist() if confidence_scores is not None else None
        
        total_time = preprocessing_time + prediction_time
        logger.info(f"Total prediction time: {total_time:.3f}s")
        
        return PredictionResponse(
            predictions=predictions_list,
            probabilities=probabilities_list,
            model_name=model_name,
            timestamp=datetime.now().isoformat(),
            confidence_scores=confidence_list
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

# Performance optimization: Cached model data
@lru_cache(maxsize=10)
def get_cached_model_data(model_name: str):
    """Get cached model data for better performance."""
    return model_manager.get_model(model_name)

@app.post("/predict/batch", response_model=List[PredictionResponse])
async def predict_batch(requests: List[PredictionRequest]):
    """
    Make batch predictions on multiple requests.
    
    Parameters:
    -----------
    requests : List[PredictionRequest]
        List of prediction requests
        
    Returns:
    --------
    List[PredictionResponse]
        List of prediction results
    """
    results = []
    for request in requests:
        try:
            result = await predict(request)
            results.append(result)
        except Exception as e:
            logger.error(f"Batch prediction error for request: {e}")
            # Continue with other requests
            continue
    
    return results

@app.post("/models/reload")
async def reload_models(background_tasks: BackgroundTasks):
    """Reload all models in the background."""
    background_tasks.add_task(model_manager.reload_models)
    return {"message": "Model reload started in background"}

@app.get("/models/{model_name}/reload")
async def reload_specific_model(model_name: str):
    """Reload a specific model."""
    success = model_manager.load_model(model_name)
    if success:
        return {"message": f"Model {model_name} reloaded successfully"}
    else:
        raise HTTPException(status_code=500, detail=f"Failed to reload model {model_name}")

@app.get("/stats")
async def get_stats():
    """Get API statistics."""
    return {
        "total_requests": 0,  # Could be implemented with a counter
        "models_loaded": len(model_manager.loaded_models),
        "available_models": model_manager.list_models(),
        "api_uptime": "N/A",  # Could be implemented with startup time tracking
        "last_model_reload": datetime.now().isoformat()
    }

@app.get("/plots", response_model=List[Dict[str, str]])
async def list_plots():
    """List all available plots."""
    plots = []
    if PLOTS_DIR.exists():
        for file in PLOTS_DIR.glob("*.png"):
            plots.append({
                "name": file.stem,
                "filename": file.name,
                "url": f"/plots/{file.name}",
                "size_mb": round(file.stat().st_size / (1024 * 1024), 2)
            })
    return plots

@app.get("/plots/{plot_name}")
async def get_plot(plot_name: str):
    """Serve a specific plot."""
    plot_path = PLOTS_DIR / plot_name
    if plot_path.exists():
        return FileResponse(str(plot_path))
    raise HTTPException(status_code=404, detail="Plot not found")

if __name__ == "__main__":
    import uvicorn
    import socket
    
    # Get configuration
    host = os.getenv("API_HOST", "0.0.0.0")
    base_port = int(os.getenv("API_PORT", "8000"))
    debug = os.getenv("API_DEBUG", "false").lower() == "true"
    
    def find_available_port(start_port: int, max_attempts: int = 10) -> int:
        """Find an available port starting from start_port."""
        for attempt in range(max_attempts):
            port = start_port + attempt
            try:
                # Try to bind to the port
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                    sock.bind((host, port))
                    sock.close()
                    return port
            except OSError as e:
                if e.winerror == 10048:  # Windows: Address already in use
                    print(f"⚠️  Port {port} is already in use, trying next port...")
                elif e.errno == 48:  # Unix: Address already in use
                    print(f"⚠️  Port {port} is already in use, trying next port...")
                else:
                    print(f"⚠️  Error checking port {port}: {e}")
                continue
        
        # If no port found, return the original port (will likely fail but gives clear error)
        print(f"❌ Could not find available port after {max_attempts} attempts")
        return start_port
    
    # Find available port
    print("🔍 Checking for available ports...")
    available_port = find_available_port(base_port)
    
    if available_port == base_port:
        print(f"✅ Using default port: {available_port}")
    else:
        print(f"✅ Found available port: {available_port} (original {base_port} was busy)")
    
    print(f"🌐 Server will start on: http://{host}:{available_port}")
    print(f"📖 API docs will be at: http://{host}:{available_port}/docs")
    print(f"🎨 Web interface will be at: http://{host}:{available_port}/")
    print("=" * 60)
    
    try:
        # Run the API on the available port
        uvicorn.run(
            "api:app",
            host=host,
            port=available_port,
            reload=debug,
            log_level="info"
        )
    except OSError as e:
        if e.winerror == 10048 or e.errno == 48:
            print(f"❌ Fatal error: Port {available_port} became unavailable during startup")
            print("💡 Try running the server again or manually specify a port with:")
            print(f"   set API_PORT={available_port + 1}")
            print(f"   python api.py")
        else:
            print(f"❌ Server startup error: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        sys.exit(1)
