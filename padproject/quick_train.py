#!/usr/bin/env python3
"""
Quick training script for Cybersecurity Attack Detection System.
This script creates optimized models for faster web interface performance.
"""

import os
import sys
import time
from pathlib import Path

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

from main import CybersecurityDetectionPipeline
from utils.config import load_config
from utils.model_persistence import ModelPersistence

def quick_train():
    """Quick training with optimized settings."""
    print("🚀 Starting Quick Training with Optimized Settings...")
    print("=" * 60)
    
    try:
        # Load optimized configuration
        config = load_config('config.yaml')
        print(f"✅ Configuration loaded: {config['dataset']['n_samples']} samples")
        
        # Initialize pipeline
        pipeline = CybersecurityDetectionPipeline('config.yaml')
        print("✅ Pipeline initialized")
        
        # Generate dataset
        print("\n📊 Generating dataset...")
        start_time = time.time()
        
        # Use smaller dataset for quick training
        n_samples = config['dataset']['n_samples']
        attack_ratio = config['dataset']['attack_ratio']
        
        from utils.dataset_generator import generate_synthetic_cybersecurity_data
        df = generate_synthetic_cybersecurity_data(
            n_samples=n_samples,
            attack_ratio=attack_ratio
        )
        
        dataset_time = time.time() - start_time
        print(f"✅ Dataset generated in {dataset_time:.2f}s: {len(df)} samples")
        
        # Train models
        print("\n🤖 Training models...")
        start_time = time.time()
        
        # Use the run_pipeline method which handles everything
        results = pipeline.run_pipeline(
            n_samples=n_samples,
            attack_ratio=attack_ratio,
            save_models=True
        )
        
        training_time = time.time() - start_time
        print("✅ All models trained and saved")
        print(f"✅ Training completed in {training_time:.2f}s")
        
        # Save models
        print("\n💾 Models saved automatically by pipeline")
        start_time = time.time()
        
        # The pipeline automatically saves models, so we just need to check what was saved
        saved_models = os.listdir(config['persistence']['models_dir'])
        save_time = time.time() - start_time
        print(f"✅ Models saved in {save_time:.2f}s")
        
        # Total time
        total_time = dataset_time + training_time + save_time
        print(f"\n🎉 Quick training completed in {total_time:.2f}s!")
        print(f"📁 Models saved to: {config['persistence']['models_dir']}")
        
        # List saved models
        saved_models = os.listdir(config['persistence']['models_dir'])
        print(f"📋 Available models: {len(saved_models)}")
        for model in saved_models:
            if model.endswith('.joblib'):
                print(f"   - {model}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during quick training: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = quick_train()
    if success:
        print("\n🚀 Ready to use the web interface!")
        print("💡 Start the API server: python api.py")
        print("🌐 Open web_interface.html in your browser")
    else:
        print("\n❌ Training failed. Check the error messages above.")
        sys.exit(1)
