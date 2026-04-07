import yaml
import os
from typing import Dict, Any

def load_config(config_path: str = 'config.yaml') -> Dict[str, Any]:
    """
    Load configuration from YAML file.
    
    Parameters:
    -----------
    config_path : str
        Path to the configuration file
        
    Returns:
    --------
    dict
        Configuration dictionary
    """
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
    
    with open(config_path, 'r') as file:
        config = yaml.safe_load(file)
    
    return config

def get_config_value(config: Dict[str, Any], key_path: str, default: Any = None) -> Any:
    """
    Get a configuration value using dot notation.
    
    Parameters:
    -----------
    config : dict
        Configuration dictionary
    key_path : str
        Dot-separated path to the configuration value (e.g., 'models.random_forest.n_estimators')
    default : any
        Default value if key is not found
        
    Returns:
    --------
    any
        Configuration value or default
    """
    keys = key_path.split('.')
    value = config
    
    try:
        for key in keys:
            value = value[key]
        return value
    except (KeyError, TypeError):
        return default

def create_directories(config: Dict[str, Any]) -> None:
    """
    Create necessary directories based on configuration.
    
    Parameters:
    -----------
    config : dict
        Configuration dictionary
    """
    directories = [
        'plots',
        'data',
        get_config_value(config, 'persistence.models_dir', 'saved_models')
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
