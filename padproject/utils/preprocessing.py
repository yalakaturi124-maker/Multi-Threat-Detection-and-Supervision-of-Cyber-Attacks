import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.neighbors import KNeighborsClassifier

def load_cybersecurity_data(file_path):
    """
    Load and preprocess cybersecurity dataset with specific attack types.
    
    Parameters:
    -----------
    file_path : str
        Path to the cybersecurity dataset
        
    Returns:
    --------
    tuple
        (X, y) where X is the feature matrix and y is the target labels
    """
    # Load the dataset
    df = pd.read_csv(file_path)
    
    # Handle categorical variables
    le = LabelEncoder()
    categorical_columns = df.select_dtypes(include=['object']).columns
    for col in categorical_columns:
        df[col] = le.fit_transform(df[col])
    
    # Separate features and target
    X = df.drop('attack_type', axis=1)  # Assuming 'attack_type' is the target column
    y = df['attack_type']
    
    # Map attack types to binary labels (0 for normal, 1 for attack)
    y = (y != 'normal').astype(int)
    
    return X.values, y.values

def z_score_normalization(data):
    """
    Perform z-score normalization on the input data.
    
    Parameters:
    -----------
    data : numpy.ndarray
        Input data to normalize
        
    Returns:
    --------
    numpy.ndarray
        Normalized data
    """
    scaler = StandardScaler()
    return scaler.fit_transform(data)

def prepare_data(data):
    """
    Prepare data for anomaly detection by handling missing values and performing normalization.
    
    Parameters:
    -----------
    data : numpy.ndarray
        Input data
        
    Returns:
    --------
    numpy.ndarray
        Processed data ready for anomaly detection
    """
    # Handle missing values
    data = np.nan_to_num(data, nan=np.nanmean(data))
    
    # Perform z-score normalization
    normalized_data = z_score_normalization(data)
    
    return normalized_data

def extract_cybersecurity_features(data):
    """
    Extract relevant features for cybersecurity attack detection.
    
    Parameters:
    -----------
    data : numpy.ndarray
        Input data
        
    Returns:
    --------
    numpy.ndarray
        Extracted features
    """
    # Add statistical features
    mean = np.mean(data, axis=1, keepdims=True)
    std = np.std(data, axis=1, keepdims=True)
    max_val = np.max(data, axis=1, keepdims=True)
    min_val = np.min(data, axis=1, keepdims=True)
    
    # Add rate-based features (assuming first few columns are rate-based)
    if data.shape[1] >= 4:
        rate_features = data[:, :4]  # Assuming first 4 columns are rate-based
        rate_mean = np.mean(rate_features, axis=1, keepdims=True)
        rate_std = np.std(rate_features, axis=1, keepdims=True)
    else:
        rate_mean = np.zeros((data.shape[0], 1))
        rate_std = np.zeros((data.shape[0], 1))
    
    # Combine all features
    features = np.hstack([
        data,  # Original features
        mean, std, max_val, min_val,  # Statistical features
        rate_mean, rate_std  # Rate-based features
    ])
    
    return features 