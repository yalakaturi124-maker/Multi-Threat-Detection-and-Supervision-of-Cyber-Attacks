# Multi-Model Cybersecurity Attack Detection System

A production-ready, comprehensive cybersecurity attack detection system that implements multiple machine learning algorithms and ensemble methods for detecting various types of network attacks in real-time.

## 🚀 Features

- **Synthetic Dataset Generation**: Realistic network traffic patterns with multiple attack types
- **Multiple Attack Types**: DoS, DDoS, PortScan, Probe, SQL Injection, XSS, Brute Force
- **Advanced ML Models**:
  - **Anomaly Detection**: K-means, DBSCAN, Isolation Forest, Local Outlier Factor (LOF)
  - **Attack Detection**: K-Nearest Neighbors (KNN), Random Forest, Z-Score, Ensemble methods
- **Comprehensive Evaluation**: ROC-AUC, PR-AUC, MCC, per-class metrics, confusion matrices
- **Feature Importance Analysis**: SHAP, permutation importance, Random Forest importance
- **Model Persistence**: Save/load trained models using joblib
- **Real-time API**: FastAPI-based web service for production deployment
- **CLI Interface**: Command-line options for flexible usage
- **Configuration Management**: YAML-based configuration for all hyperparameters

## 📁 Project Structure

```
padproject/
├── config.yaml                 # Configuration file with all hyperparameters
├── main.py                     # Main pipeline with CLI interface
├── api.py                      # FastAPI web service for real-time predictions
├── test_api.py                 # Test client for the API
├── models/
│   └── clustering.py          # All ML models implementation
├── utils/
│   ├── config.py              # Configuration loader and utilities
│   ├── dataset_generator.py   # Synthetic dataset generation
│   ├── metrics.py             # Enhanced evaluation metrics
│   ├── model_persistence.py   # Model saving/loading utilities
│   └── feature_importance.py  # Feature importance analysis
├── data/                       # Dataset storage
├── plots/                      # Generated visualizations
├── saved_models/               # Trained model storage
├── requirements.txt            # Project dependencies
└── README.md                   # This file
```

## 🛠️ Setup

### Prerequisites
- Python 3.8+
- pip or conda

### Installation

1. **Clone the repository**:
```bash
git clone <repository-url>
cd padproject
```

2. **Create a virtual environment**:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Create required directories**:
```bash
mkdir -p data plots saved_models
```

## 🚀 Usage

### 1. Training and Evaluation

#### Basic Usage
```bash
# Run with default configuration
python main.py

# Run with custom parameters
python main.py --n_samples 5000 --attack_ratio 0.3

# Use custom configuration file
python main.py --config custom_config.yaml
```

#### CLI Options
```bash
python main.py --help

Options:
  --config CONFIG        Path to configuration file (default: config.yaml)
  --n_samples N_SAMPLES  Number of samples to generate
  --attack_ratio RATIO   Ratio of attack samples
  --save_models          Save trained models (default: True)
  --list_models          List saved models
  --load_model MODEL     Load a specific saved model
```

#### Model Management
```bash
# List saved models
python main.py --list_models

# Load a specific model
python main.py --load_model random_forest_0
```

### 2. Real-time API Service

#### Start the API Server
```bash
# Start with default settings
python api.py

# Start with custom settings
API_HOST=0.0.0.0 API_PORT=8080 python api.py
```

#### API Endpoints

- **GET** `/` - API information
- **GET** `/health` - Health check
- **GET** `/models` - List available models
- **GET** `/models/{model_name}` - Get model information
- **POST** `/predict` - Make predictions
- **POST** `/predict/batch` - Batch predictions
- **POST** `/models/reload` - Reload all models
- **GET** `/stats` - API statistics

#### Example API Usage
```bash
# Test the API
python test_api.py

# Make predictions via curl
curl -X POST "http://localhost:8000/predict" \
     -H "Content-Type: application/json" \
     -d '{
       "data": [{
         "src_ip": "192.168.1.1",
         "dst_ip": "10.0.0.1",
         "src_mac": "00:1B:44:11:3A:B1",
         "dst_mac": "00:1B:44:11:3A:C1",
         "protocol": "TCP",
         "tcp_flags": "SYN",
         "src_port": 1024,
         "dst_port": 80,
         "packet_size": 64,
         "packet_count": 1,
         "byte_count": 64,
         "flow_duration": 0.1
       }],
       "model_name": "ensemble"
     }'
```

## 📊 Model Details

### Anomaly Detection Models
- **K-means**: Clustering-based anomaly detection with dynamic thresholding
- **DBSCAN**: Density-based clustering for noise point identification
- **Isolation Forest**: Tree-based anomaly detection
- **Local Outlier Factor (LOF)**: Density-based outlier detection
- **Ensemble**: Majority voting over all anomaly detection methods

### Attack Detection Models
- **K-Nearest Neighbors (KNN)**: Distance-based classification with probability outputs
- **Random Forest**: Ensemble tree-based classifier with feature importance
- **DBSCAN**: Clustering-based attack detection
- **Isolation Forest**: Anomaly-based attack detection
- **Z-Score**: Statistical thresholding method
- **Ensemble**: Weighted voting over all detection methods

## 📈 Evaluation Metrics

The system provides comprehensive evaluation including:

### Basic Metrics
- Accuracy, Precision, Recall, F1-Score
- Balanced Accuracy, Matthews Correlation Coefficient (MCC)

### Advanced Metrics
- ROC-AUC Score
- Precision-Recall AUC
- Per-class metrics for multi-class scenarios
- Confusion matrices with detailed analysis

### Visualizations
- ROC curves comparison
- Precision-Recall curves
- Feature importance plots (SHAP, permutation, Random Forest)
- Model performance comparison charts
- Confusion matrix heatmaps

## ⚙️ Configuration

The `config.yaml` file contains all configurable parameters:

```yaml
# Dataset Configuration
dataset:
  n_samples: 10000
  attack_ratio: 0.2
  test_size: 0.2
  random_state: 42

# Model Hyperparameters
models:
  random_forest:
    n_estimators: 100
    max_depth: 10
    min_samples_split: 2

# Preprocessing
preprocessing:
  pca_variance: 0.95
  categorical_features: [src_ip, dst_ip, src_mac, dst_mac, protocol, tcp_flags]

# API Configuration
api:
  host: '0.0.0.0'
  port: 8000
  debug: false
```

## 🔧 Customization

### Adding New Models
1. Implement the model in `models/clustering.py`
2. Add hyperparameters to `config.yaml`
3. Update the evaluation pipeline in `main.py`

### Custom Metrics
1. Extend `utils/metrics.py` with new evaluation functions
2. Update the metrics list in `config.yaml`
3. Integrate with the visualization pipeline

### API Extensions
1. Add new endpoints in `api.py`
2. Extend the data models for new input types
3. Update the preprocessing pipeline as needed

## 📊 Output and Results

### Generated Files
- **Plots**: Comprehensive visualizations in `plots/` directory
- **Models**: Trained models saved in `saved_models/` directory
- **Data**: Generated datasets in `data/` directory

### Key Visualizations
- Attack type distribution
- Model performance comparison
- ROC and PR curves
- Feature importance analysis
- Confusion matrices
- Performance metrics overview

## 🚀 Deployment

### Production Deployment
1. **Train models**: Run `python main.py` to generate and save models
2. **Start API**: Run `python api.py` to start the web service
3. **Load balancer**: Configure reverse proxy (nginx, Apache)
4. **Monitoring**: Add logging and metrics collection
5. **Scaling**: Deploy multiple API instances behind load balancer

### Docker Deployment
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["python", "api.py"]
```

### Environment Variables
- `API_HOST`: API host address (default: 0.0.0.0)
- `API_PORT`: API port (default: 8000)
- `API_DEBUG`: Enable debug mode (default: false)

## 🧪 Testing

### Unit Tests
```bash
# Run tests (when implemented)
python -m pytest tests/
```

### API Testing
```bash
# Test the API client
python test_api.py

# Manual API testing
curl http://localhost:8000/health
```

### Model Validation
```bash
# Validate saved models
python main.py --list_models
python main.py --load_model <model_name>
```

## 📚 API Documentation

Once the API is running, visit:
- **Interactive API docs**: `http://localhost:8000/docs`
- **ReDoc documentation**: `http://localhost:8000/redoc`
- **OpenAPI schema**: `http://localhost:8000/openapi.json`

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- scikit-learn for machine learning algorithms
- FastAPI for the web framework
- SHAP for model interpretability
- The cybersecurity research community

## 📞 Support

For questions and support:
- Create an issue in the repository
- Check the API documentation at `/docs`
- Review the configuration examples in `config.yaml`

---

**Note**: This system is designed for research and educational purposes. For production cybersecurity applications, ensure proper validation, testing, and compliance with security standards. 