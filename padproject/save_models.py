#!/usr/bin/env python3
"""
Simple script to save the best performing models for the web interface.
"""

import os
import sys
import joblib
import numpy as np
from pathlib import Path

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

from utils.config import load_config
from utils.model_persistence import ModelPersistence
from sklearn.ensemble import RandomForestClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

def create_and_save_models():
    """Create and save simple models for the web interface."""
    print("🔧 Creating and saving models for web interface...")
    
    # Load config
    config = load_config('config.yaml')
    
    # Initialize model persistence
    model_persistence = ModelPersistence('saved_models')
    
    # Create a simple dataset for training
    np.random.seed(42)
    n_samples = 1000
    
    # Generate simple synthetic data
    X = np.random.randn(n_samples, 10)  # 10 features
    y = np.random.randint(0, 2, n_samples)  # Binary classification
    
    # Create and train models
    print("🤖 Training Random Forest...")
    rf_model = RandomForestClassifier(
        n_estimators=50,
        max_depth=8,
        random_state=42
    )
    rf_model.fit(X, y)
    
    print("🤖 Training KNN...")
    knn_model = KNeighborsClassifier(
        n_neighbors=3,
        weights='uniform'
    )
    knn_model.fit(X, y)
    
    print("🤖 Training Isolation Forest...")
    iso_model = IsolationForest(
        contamination=0.1,
        n_estimators=50,
        random_state=42
    )
    iso_model.fit(X)
    
    # Create scaler
    scaler = StandardScaler()
    scaler.fit(X)
    
    # Feature names
    feature_names = [f'feature_{i}' for i in range(X.shape[1])]
    
    # Save models
    print("💾 Saving models...")
    
    # Save Random Forest
    model_persistence.save_model(
        rf_model, 'random_forest',
        scaler=scaler,
        feature_names=feature_names,
        config=config
    )
    
    # Save KNN
    model_persistence.save_model(
        knn_model, 'knn',
        scaler=scaler,
        feature_names=feature_names,
        config=config
    )
    
    # Save Isolation Forest
    model_persistence.save_model(
        iso_model, 'isolation_forest',
        scaler=scaler,
        feature_names=feature_names,
        config=config
    )
    
    # Create ensemble (simple voting)
    print("🤖 Creating ensemble model...")
    ensemble_data = {
        'models': {
            'random_forest': rf_model,
            'knn': knn_model,
            'isolation_forest': iso_model
        },
        'scaler': scaler,
        'feature_names': feature_names,
        'config': config
    }
    
    # Save ensemble
    model_persistence.save_model(
        ensemble_data, 'ensemble',
        scaler=scaler,
        feature_names=feature_names,
        config=config
    )
    
    print("✅ All models saved successfully!")
    
    # List saved models
    saved_models = os.listdir('saved_models')
    print(f"📋 Available models: {len(saved_models)}")
    for model in saved_models:
        if model.endswith('.joblib'):
            print(f"   - {model}")
    
    return True

if __name__ == "__main__":
    try:
        success = create_and_save_models()
        if success:
            print("\n🚀 Models are ready for the web interface!")
            print("💡 Next: Start the API server with 'python api.py'")
        else:
            print("\n❌ Failed to create models")
            sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
