#!/usr/bin/env python3
"""
Fast training script for Cybersecurity Attack Detection System.
This creates lightweight models optimized for web interface speed.
"""

import os
import sys
import time
import numpy as np
import joblib
from pathlib import Path

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from utils.config import load_config
from utils.model_persistence import ModelPersistence

def fast_train():
    """Fast training with lightweight models."""
    print("🚀 Starting Fast Training for Web Interface...")
    print("=" * 60)
    
    try:
        # Load config
        config = load_config('config.yaml')
        print(f"✅ Configuration loaded")
        
        # Initialize model persistence
        model_persistence = ModelPersistence('saved_models')
        
        # Create small, fast dataset
        print("\n📊 Generating fast dataset...")
        start_time = time.time()
        
        # Generate simple synthetic data (1000 samples, 10 features)
        np.random.seed(42)
        n_samples = 1000
        n_features = 10
        
        X = np.random.randn(n_samples, n_features).astype(np.float32)
        y = np.random.randint(0, 2, n_samples)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        dataset_time = time.time() - start_time
        print(f"✅ Dataset generated in {dataset_time:.2f}s: {len(X)} samples")
        
        # Create scaler
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # Feature names
        feature_names = [f'feature_{i}' for i in range(n_features)]
        
        # Train models quickly
        print("\n🤖 Training lightweight models...")
        start_time = time.time()
        
        # 1. Random Forest (fast)
        print("   Training Random Forest...")
        rf_model = RandomForestClassifier(
            n_estimators=25,  # Reduced for speed
            max_depth=6,       # Reduced for speed
            random_state=42,
            n_jobs=-1          # Use all cores
        )
        rf_model.fit(X_train_scaled, y_train)
        
        # 2. KNN (very fast)
        print("   Training KNN...")
        knn_model = KNeighborsClassifier(
            n_neighbors=3,
            weights='uniform',
            n_jobs=-1
        )
        knn_model.fit(X_train_scaled, y_train)
        
        # 3. Isolation Forest (fast)
        print("   Training Isolation Forest...")
        iso_model = IsolationForest(
            contamination=0.1,
            n_estimators=25,  # Reduced for speed
            random_state=42,
            n_jobs=-1
        )
        iso_model.fit(X_train_scaled)
        
        training_time = time.time() - start_time
        print(f"✅ All models trained in {training_time:.2f}s")
        
        # Quick evaluation
        print("\n📊 Quick evaluation...")
        rf_score = rf_model.score(X_test_scaled, y_test)
        knn_score = knn_model.score(X_test_scaled, y_test)
        
        print(f"   Random Forest accuracy: {rf_score:.3f}")
        print(f"   KNN accuracy: {knn_score:.3f}")
        
        # Save models
        print("\n💾 Saving models...")
        start_time = time.time()
        
        # Save individual models
        model_persistence.save_model(
            rf_model, 'random_forest',
            scaler=scaler,
            feature_names=feature_names,
            config=config
        )
        
        model_persistence.save_model(
            knn_model, 'knn',
            scaler=scaler,
            feature_names=feature_names,
            config=config
        )
        
        model_persistence.save_model(
            iso_model, 'isolation_forest',
            scaler=scaler,
            feature_names=feature_names,
            config=config
        )
        
        # Create and save ensemble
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
        
        model_persistence.save_model(
            ensemble_data, 'ensemble',
            scaler=scaler,
            feature_names=feature_names,
            config=config
        )
        
        save_time = time.time() - start_time
        print(f"✅ All models saved in {save_time:.2f}s")
        
        # Total time
        total_time = dataset_time + training_time + save_time
        print(f"\n🎉 Fast training completed in {total_time:.2f}s!")
        
        # List saved models
        saved_models = os.listdir('saved_models')
        print(f"📋 Available models: {len(saved_models)}")
        for model in saved_models:
            if model.endswith('.joblib'):
                print(f"   - {model}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during fast training: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = fast_train()
    if success:
        print("\n🚀 Ready to use the web interface!")
        print("💡 Start the API server: python api.py")
        print("🌐 Open http://localhost:8000 in your browser")
    else:
        print("\n❌ Training failed. Check the error messages above.")
        sys.exit(1)
