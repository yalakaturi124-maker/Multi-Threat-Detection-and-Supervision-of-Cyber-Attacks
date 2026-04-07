import joblib
import os
from typing import Dict, Any, Tuple
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA

class ModelPersistence:
    """
    Utility class for saving and loading trained models and preprocessing components.
    """
    
    def __init__(self, models_dir: str = 'saved_models'):
        """
        Initialize ModelPersistence.
        
        Parameters:
        -----------
        models_dir : str
            Directory to save/load models
        """
        self.models_dir = models_dir
        os.makedirs(models_dir, exist_ok=True)
    
    def save_model(self, model, model_name: str, scaler=None, pca=None, 
                   feature_names=None, config=None) -> str:
        """
        Save a trained model and associated components.
        
        Parameters:
        -----------
        model : object
            Trained model to save
        model_name : str
            Name for the saved model
        scaler : StandardScaler, optional
            Fitted scaler for preprocessing
        pca : PCA, optional
            Fitted PCA for dimensionality reduction
        feature_names : list, optional
            Names of features used for training
        config : dict, optional
            Configuration used for training
            
        Returns:
        --------
        str
            Path to the saved model
        """
        model_path = os.path.join(self.models_dir, f"{model_name}.joblib")
        
        # Prepare model data
        model_data = {
            'model': model,
            'scaler': scaler,
            'pca': pca,
            'feature_names': feature_names,
            'config': config,
            'model_name': model_name
        }
        
        # Save model
        joblib.dump(model_data, model_path)
        print(f"Model saved to: {model_path}")
        
        return model_path
    
    def load_model(self, model_name: str) -> Tuple[Any, StandardScaler, PCA, list, dict]:
        """
        Load a saved model and associated components.
        
        Parameters:
        -----------
        model_name : str
            Name of the model to load
            
        Returns:
        --------
        tuple
            (model, scaler, pca, feature_names, config)
        """
        model_path = os.path.join(self.models_dir, f"{model_name}.joblib")
        
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model not found: {model_path}")
        
        # Load model data
        model_data = joblib.load(model_path)
        
        print(f"Model loaded from: {model_path}")
        
        return (model_data['model'], model_data['scaler'], 
                model_data['pca'], model_data['feature_names'], 
                model_data['config'])
    
    def list_saved_models(self) -> list:
        """
        List all saved models.
        
        Returns:
        --------
        list
            List of saved model names
        """
        if not os.path.exists(self.models_dir):
            return []
        
        models = []
        for file in os.listdir(self.models_dir):
            if file.endswith('.joblib'):
                models.append(file.replace('.joblib', ''))
        
        return models
    
    def delete_model(self, model_name: str) -> bool:
        """
        Delete a saved model.
        
        Parameters:
        -----------
        model_name : str
            Name of the model to delete
            
        Returns:
        --------
        bool
            True if successful, False otherwise
        """
        model_path = os.path.join(self.models_dir, f"{model_name}.joblib")
        
        if os.path.exists(model_path):
            os.remove(model_path)
            print(f"Model deleted: {model_path}")
            return True
        else:
            print(f"Model not found: {model_path}")
            return False
    
    def save_ensemble_model(self, models: Dict[str, Any], ensemble_name: str, 
                           weights: Dict[str, float] = None, config: dict = None) -> str:
        """
        Save an ensemble of models.
        
        Parameters:
        -----------
        models : dict
            Dictionary of trained models
        ensemble_name : str
            Name for the ensemble
        weights : dict, optional
            Weights for each model in the ensemble
        config : dict, optional
            Configuration used for training
            
        Returns:
        --------
        str
            Path to the saved ensemble
        """
        ensemble_path = os.path.join(self.models_dir, f"{ensemble_name}_ensemble.joblib")
        
        # Prepare ensemble data
        ensemble_data = {
            'models': models,
            'weights': weights,
            'config': config,
            'ensemble_name': ensemble_name
        }
        
        # Save ensemble
        joblib.dump(ensemble_data, ensemble_path)
        print(f"Ensemble model saved to: {ensemble_path}")
        
        return ensemble_path
    
    def load_ensemble_model(self, ensemble_name: str) -> Tuple[Dict[str, Any], Dict[str, float], dict]:
        """
        Load a saved ensemble model.
        
        Parameters:
        -----------
        ensemble_name : str
            Name of the ensemble to load
            
        Returns:
        --------
        tuple
            (models, weights, config)
        """
        ensemble_path = os.path.join(self.models_dir, f"{ensemble_name}_ensemble.joblib")
        
        if not os.path.exists(ensemble_path):
            raise FileNotFoundError(f"Ensemble model not found: {ensemble_path}")
        
        # Load ensemble data
        ensemble_data = joblib.load(ensemble_path)
        
        print(f"Ensemble model loaded from: {ensemble_path}")
        
        return (ensemble_data['models'], ensemble_data['weights'], 
                ensemble_data['config'])
    
    def get_model_info(self, model_name: str) -> dict:
        """
        Get information about a saved model.
        
        Parameters:
        -----------
        model_name : str
            Name of the model
            
        Returns:
        --------
        dict
            Model information
        """
        model_path = os.path.join(self.models_dir, f"{model_name}.joblib")
        
        if not os.path.exists(model_path):
            return {}
        
        # Load model data
        model_data = joblib.load(model_path)
        
        # Get file size
        file_size = os.path.getsize(model_path)
        
        info = {
            'model_name': model_data.get('model_name', model_name),
            'file_size_mb': round(file_size / (1024 * 1024), 2),
            'has_scaler': model_data.get('scaler') is not None,
            'has_pca': model_data.get('pca') is not None,
            'has_feature_names': model_data.get('feature_names') is not None,
            'has_config': model_data.get('config') is not None,
            'model_type': type(model_data['model']).__name__
        }
        
        return info
