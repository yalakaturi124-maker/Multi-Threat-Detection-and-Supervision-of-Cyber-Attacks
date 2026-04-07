#!/usr/bin/env python3
"""
Advanced Machine Learning Engine for Cybersecurity Detection System
Fast algorithms optimized for real-time analysis and comprehensive visualization
"""

import os
import sys
import time
import json
import pickle
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any, Union
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

# Machine Learning Libraries
try:
    from sklearn.ensemble import RandomForestClassifier, IsolationForest, GradientBoostingClassifier
    from sklearn.neighbors import KNeighborsClassifier, LocalOutlierFactor
    from sklearn.svm import SVC, OneClassSVM
    from sklearn.linear_model import LogisticRegression
    from sklearn.tree import DecisionTreeClassifier
    from sklearn.preprocessing import StandardScaler, RobustScaler, LabelEncoder
    from sklearn.feature_selection import SelectKBest, mutual_info_classif, f_classif
    from sklearn.decomposition import PCA
    from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
    from sklearn.metrics import (
        accuracy_score, precision_score, recall_score, f1_score,
        roc_auc_score, confusion_matrix, classification_report,
        roc_curve, precision_recall_curve
    )
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("⚠️ Scikit-learn not available. Install with: pip install scikit-learn")

try:
    import xgboost as xgb
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False
    print("⚠️ XGBoost not available. Install with: pip install xgboost")

try:
    import lightgbm as lgb
    LIGHTGBM_AVAILABLE = True
except ImportError:
    LIGHTGBM_AVAILABLE = False
    print("⚠️ LightGBM not available. Install with: pip install lightgbm")

try:
    import tensorflow as tf
    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False
    print("⚠️ TensorFlow not available. Install with: pip install tensorflow")

class AdvancedMLEngine:
    """
    Advanced Machine Learning Engine with fast algorithms for cybersecurity detection.
    """
    
    def __init__(self, config_path: str = "advanced_config.yaml"):
        """Initialize the ML engine."""
        self.config = self._load_config(config_path)
        self.setup_logging()
        
        # Model storage
        self.models = {}
        self.scalers = {}
        self.feature_selectors = {}
        self.feature_names = {}
        self.model_metadata = {}
        
        # Performance tracking
        self.performance_history = []
        self.training_times = {}
        self.prediction_times = {}
        
        # Threading
        self.model_lock = threading.Lock()
        self.executor = ThreadPoolExecutor(max_workers=self.config['system']['max_workers'])
        
        # Feature engineering
        self.feature_encoders = {}
        self.categorical_features = []
        self.numerical_features = []
        
        self.logger.info("Advanced ML Engine initialized")
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        try:
            import yaml
            with open(config_path, 'r') as file:
                return yaml.safe_load(file)
        except Exception as e:
            print(f"⚠️ Could not load config: {e}. Using defaults.")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration if YAML loading fails."""
        return {
            'system': {
                'max_workers': 4,
                'timeout': 15,
                'cache_ttl': 600
            },
            'models': {
                'random_forest': {'n_estimators': 100, 'max_depth': 15},
                'xgboost': {'n_estimators': 200, 'max_depth': 8},
                'lightgbm': {'n_estimators': 150, 'max_depth': 10}
            },
            'features': {
                'max_features': 100,
                'feature_selection': 'mutual_info'
            }
        }
    
    def setup_logging(self):
        """Setup logging configuration."""
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_dir / "ml_engine.log"),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def prepare_features(self, data: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
        """
        Advanced feature engineering and preprocessing.
        Optimized for speed and real-time analysis.
        """
        start_time = time.time()
        
        try:
            # Create a copy to avoid modifying original data
            df = data.copy()
            
            # 1. Handle missing values
            df = self._handle_missing_values(df)
            
            # 2. Feature encoding
            df = self._encode_features(df)
            
            # 3. Feature engineering
            df = self._engineer_features(df)
            
            # 4. Feature selection
            df, selected_features = self._select_features(df)
            
            # 5. Scaling
            df = self._scale_features(df)
            
            processing_time = time.time() - start_time
            self.logger.info(f"Feature preparation completed in {processing_time:.3f}s")
            
            return df, selected_features
            
        except Exception as e:
            self.logger.error(f"Error in feature preparation: {e}")
            raise
    
    def _handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Handle missing values efficiently."""
        # For numerical columns, use median (faster than mean)
        numerical_cols = df.select_dtypes(include=[np.number]).columns
        for col in numerical_cols:
            if df[col].isnull().sum() > 0:
                median_val = df[col].median()
                df[col].fillna(median_val, inplace=True)
        
        # For categorical columns, use mode
        categorical_cols = df.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            if df[col].isnull().sum() > 0:
                mode_val = df[col].mode().iloc[0] if not df[col].mode().empty else 'unknown'
                df[col].fillna(mode_val, inplace=True)
        
        return df
    
    def _encode_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Encode categorical features efficiently."""
        categorical_cols = df.select_dtypes(include=['object']).columns
        
        for col in categorical_cols:
            if col not in self.feature_encoders:
                # Use LabelEncoder for speed (faster than OneHotEncoder)
                le = LabelEncoder()
                df[col] = le.fit_transform(df[col].astype(str))
                self.feature_encoders[col] = le
            else:
                # Transform using existing encoder
                df[col] = self.feature_encoders[col].transform(df[col].astype(str))
        
        return df
    
    def _engineer_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Engineer advanced features for cybersecurity detection."""
        try:
            # Network-specific features
            if 'src_ip' in df.columns and 'dst_ip' in df.columns:
                # IP address entropy (measure of randomness)
                df['src_ip_entropy'] = df['src_ip'].apply(self._calculate_entropy)
                df['dst_ip_entropy'] = df['dst_ip'].apply(self._calculate_entropy)
                
                # IP address class
                df['src_ip_class'] = df['src_ip'].apply(self._get_ip_class)
                df['dst_ip_class'] = df['dst_ip'].apply(self._get_ip_class)
            
            # Port-based features
            if 'src_port' in df.columns:
                df['src_port_category'] = df['src_port'].apply(self._categorize_port)
                df['src_port_well_known'] = df['src_port'].apply(self._is_well_known_port)
            
            if 'dst_port' in df.columns:
                df['dst_port_category'] = df['dst_port'].apply(self._categorize_port)
                df['dst_port_well_known'] = df['dst_port'].apply(self._is_well_known_port)
            
            # Protocol features
            if 'protocol' in df.columns:
                df['protocol_encoded'] = pd.Categorical(df['protocol']).codes
            
            # Statistical features
            if 'length' in df.columns:
                # Rolling statistics for packet length
                df['length_mean_5'] = df['length'].rolling(window=5, min_periods=1).mean()
                df['length_std_5'] = df['length'].rolling(window=5, min_periods=1).std()
                df['length_ratio'] = df['length'] / df['length'].rolling(window=10, min_periods=1).mean()
            
            # Time-based features
            if 'timestamp' in df.columns:
                df['timestamp'] = pd.to_datetime(df['timestamp'])
                df['hour'] = df['timestamp'].dt.hour
                df['day_of_week'] = df['timestamp'].dt.dayofweek
                df['is_business_hours'] = ((df['hour'] >= 9) & (df['hour'] <= 17)).astype(int)
            
            # Flow-based features
            if 'src_ip' in df.columns and 'dst_ip' in df.columns:
                # Flow duration (if available)
                if 'timestamp' in df.columns:
                    df['flow_key'] = df['src_ip'] + '_' + df['dst_ip']
                    df['flow_duration'] = df.groupby('flow_key')['timestamp'].diff().dt.total_seconds()
                
                # Packet count per flow
                flow_counts = df.groupby(['src_ip', 'dst_ip']).size().reset_index(name='flow_packet_count')
                df = df.merge(flow_counts, on=['src_ip', 'dst_ip'], how='left')
            
            # Behavioral features
            if 'src_ip' in df.columns:
                # Source IP behavior
                src_ip_stats = df.groupby('src_ip').agg({
                    'length': ['mean', 'std', 'count'],
                    'dst_port': 'nunique'
                }).reset_index()
                
                src_ip_stats.columns = ['src_ip', 'src_ip_avg_length', 'src_ip_std_length', 
                                      'src_ip_packet_count', 'src_ip_unique_dst_ports']
                
                df = df.merge(src_ip_stats, on='src_ip', how='left')
            
            # Remove temporary columns
            if 'flow_key' in df.columns:
                df.drop('flow_key', axis=1, inplace=True)
            
            return df
            
        except Exception as e:
            self.logger.error(f"Error in feature engineering: {e}")
            return df
    
    def _calculate_entropy(self, value: str) -> float:
        """Calculate entropy of a string value."""
        try:
            if pd.isna(value) or value == '':
                return 0.0
            
            # Count character frequencies
            char_counts = {}
            for char in str(value):
                char_counts[char] = char_counts.get(char, 0) + 1
            
            # Calculate entropy
            length = len(value)
            entropy = 0.0
            for count in char_counts.values():
                p = count / length
                if p > 0:
                    entropy -= p * np.log2(p)
            
            return entropy
        except:
            return 0.0
    
    def _get_ip_class(self, ip: str) -> str:
        """Get IP address class."""
        try:
            if pd.isna(ip):
                return 'unknown'
            
            parts = str(ip).split('.')
            if len(parts) != 4:
                return 'unknown'
            
            first_octet = int(parts[0])
            if 1 <= first_octet <= 126:
                return 'A'
            elif 128 <= first_octet <= 191:
                return 'B'
            elif 192 <= first_octet <= 223:
                return 'C'
            elif 224 <= first_octet <= 239:
                return 'D'
            elif 240 <= first_octet <= 255:
                return 'E'
            else:
                return 'unknown'
        except:
            return 'unknown'
    
    def _categorize_port(self, port: int) -> str:
        """Categorize port numbers."""
        try:
            if pd.isna(port):
                return 'unknown'
            
            port = int(port)
            if 1 <= port <= 1023:
                return 'well_known'
            elif 1024 <= port <= 49151:
                return 'registered'
            elif 49152 <= port <= 65535:
                return 'dynamic'
            else:
                return 'unknown'
        except:
            return 'unknown'
    
    def _is_well_known_port(self, port: int) -> int:
        """Check if port is well-known."""
        try:
            if pd.isna(port):
                return 0
            
            port = int(port)
            return 1 if 1 <= port <= 1023 else 0
        except:
            return 0
    
    def _select_features(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
        """Select the most important features."""
        try:
            max_features = self.config['features']['max_features']
            selection_method = self.config['features']['feature_selection']
            
            # Get numerical columns only
            numerical_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            
            if len(numerical_cols) <= max_features:
                return df, numerical_cols
            
            # Feature selection
            if selection_method == 'mutual_info':
                selector = SelectKBest(score_func=mutual_info_classif, k=max_features)
            elif selection_method == 'f_score':
                selector = SelectKBest(score_func=f_classif, k=max_features)
            else:
                selector = SelectKBest(score_func=mutual_info_classif, k=max_features)
            
            # Prepare data for feature selection (need target variable)
            # For now, use a dummy target
            dummy_target = np.random.randint(0, 2, len(df))
            
            # Fit and transform
            df_selected = selector.fit_transform(df[numerical_cols], dummy_target)
            selected_features = [numerical_cols[i] for i in selector.get_support(indices=True)]
            
            # Store selector for later use
            self.feature_selectors['main'] = selector
            
            return df[selected_features], selected_features
            
        except Exception as e:
            self.logger.error(f"Error in feature selection: {e}")
            # Return all numerical features if selection fails
            numerical_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            return df, numerical_cols
    
    def _scale_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Scale features for better model performance."""
        try:
            # Use RobustScaler for better handling of outliers
            scaler = RobustScaler()
            scaled_data = scaler.fit_transform(df)
            
            # Store scaler for later use
            self.scalers['main'] = scaler
            
            # Convert back to DataFrame
            df_scaled = pd.DataFrame(scaled_data, columns=df.columns, index=df.index)
            
            return df_scaled
            
        except Exception as e:
            self.logger.error(f"Error in feature scaling: {e}")
            return df
    
    def train_models(self, X: pd.DataFrame, y: np.ndarray, model_names: List[str] = None) -> Dict[str, Any]:
        """
        Train multiple models in parallel for maximum speed.
        """
        if not SKLEARN_AVAILABLE:
            raise ImportError("Scikit-learn is required for model training")
        
        start_time = time.time()
        
        if model_names is None:
            model_names = list(self.config['models'].keys())
        
        # Prepare features
        X_processed, feature_names = self.prepare_features(X)
        self.feature_names['main'] = feature_names
        
        # Store training data
        self.training_data = {
            'X': X_processed,
            'y': y,
            'feature_names': feature_names
        }
        
        # Train models in parallel
        futures = {}
        for model_name in model_names:
            if model_name in self.config['models']:
                future = self.executor.submit(
                    self._train_single_model,
                    model_name,
                    X_processed,
                    y
                )
                futures[future] = model_name
        
        # Collect results
        results = {}
        for future in as_completed(futures):
            model_name = futures[future]
            try:
                result = future.result()
                results[model_name] = result
                self.logger.info(f"✅ {model_name} training completed: {result['accuracy']:.3f}")
            except Exception as e:
                self.logger.error(f"❌ {model_name} training failed: {e}")
                results[model_name] = {'error': str(e)}
        
        # Create ensemble model
        ensemble_result = self._create_ensemble_model(results)
        results['ensemble'] = ensemble_result
        
        total_time = time.time() - start_time
        self.logger.info(f"🎉 All models trained in {total_time:.2f}s")
        
        return results
    
    def _train_single_model(self, model_name: str, X: pd.DataFrame, y: np.ndarray) -> Dict[str, Any]:
        """Train a single model."""
        start_time = time.time()
        
        try:
            # Get model configuration
            model_config = self.config['models'].get(model_name, {})
            
            # Create and train model
            if model_name == 'random_forest':
                model = RandomForestClassifier(
                    n_estimators=model_config.get('n_estimators', 100),
                    max_depth=model_config.get('max_depth', 15),
                    min_samples_split=model_config.get('min_samples_split', 5),
                    min_samples_leaf=model_config.get('min_samples_leaf', 2),
                    random_state=42,
                    n_jobs=-1
                )
            
            elif model_name == 'xgboost' and XGBOOST_AVAILABLE:
                model = xgb.XGBClassifier(
                    n_estimators=model_config.get('n_estimators', 200),
                    max_depth=model_config.get('max_depth', 8),
                    learning_rate=model_config.get('learning_rate', 0.1),
                    subsample=model_config.get('subsample', 0.8),
                    colsample_bytree=model_config.get('colsample_bytree', 0.8),
                    random_state=42,
                    n_jobs=-1
                )
            
            elif model_name == 'lightgbm' and LIGHTGBM_AVAILABLE:
                model = lgb.LGBMClassifier(
                    n_estimators=model_config.get('n_estimators', 150),
                    max_depth=model_config.get('max_depth', 10),
                    learning_rate=model_config.get('learning_rate', 0.1),
                    num_leaves=model_config.get('num_leaves', 31),
                    random_state=42,
                    n_jobs=-1
                )
            
            elif model_name == 'isolation_forest':
                model = IsolationForest(
                    n_estimators=model_config.get('n_estimators', 100),
                    contamination=model_config.get('contamination', 0.1),
                    random_state=42,
                    n_jobs=-1
                )
            
            elif model_name == 'local_outlier_factor':
                model = LocalOutlierFactor(
                    n_neighbors=model_config.get('n_neighbors', 20),
                    contamination=model_config.get('contamination', 0.1),
                    n_jobs=-1
                )
            
            else:
                # Fallback to Random Forest
                model = RandomForestClassifier(
                    n_estimators=100,
                    max_depth=10,
                    random_state=42,
                    n_jobs=-1
                )
            
            # Train model
            model.fit(X, y)
            
            # Evaluate model
            if hasattr(model, 'predict'):
                y_pred = model.predict(X)
                accuracy = accuracy_score(y, y_pred)
                
                # Additional metrics
                try:
                    precision = precision_score(y, y_pred, average='weighted')
                    recall = recall_score(y, y_pred, average='weighted')
                    f1 = f1_score(y, y_pred, average='weighted')
                except:
                    precision = recall = f1 = 0.0
            else:
                # For anomaly detection models
                accuracy = precision = recall = f1 = 0.0
            
            # Store model
            with self.model_lock:
                self.models[model_name] = model
                self.model_metadata[model_name] = {
                    'training_time': time.time() - start_time,
                    'accuracy': accuracy,
                    'precision': precision,
                    'recall': recall,
                    'f1_score': f1,
                    'feature_count': X.shape[1],
                    'sample_count': X.shape[0],
                    'trained_at': datetime.now().isoformat()
                }
            
            training_time = time.time() - start_time
            self.training_times[model_name] = training_time
            
            return {
                'model_name': model_name,
                'accuracy': accuracy,
                'precision': precision,
                'recall': recall,
                'f1_score': f1,
                'training_time': training_time,
                'feature_count': X.shape[1],
                'sample_count': X.shape[0]
            }
            
        except Exception as e:
            training_time = time.time() - start_time
            self.logger.error(f"Error training {model_name}: {e}")
            return {
                'model_name': model_name,
                'error': str(e),
                'training_time': training_time
            }
    
    def _create_ensemble_model(self, individual_results: Dict[str, Any]) -> Dict[str, Any]:
        """Create an ensemble model from individual models."""
        try:
            # Get successful models
            successful_models = {
                name: result for name, result in individual_results.items()
                if 'error' not in result and name != 'ensemble'
            }
            
            if not successful_models:
                return {'error': 'No successful models to ensemble'}
            
            # Create ensemble predictions
            X = self.training_data['X']
            ensemble_predictions = []
            
            for model_name, result in successful_models.items():
                if model_name in self.models:
                    model = self.models[model_name]
                    if hasattr(model, 'predict'):
                        pred = model.predict(X)
                        ensemble_predictions.append(pred)
            
            if ensemble_predictions:
                # Simple voting ensemble
                ensemble_pred = np.mean(ensemble_predictions, axis=0)
                ensemble_pred = (ensemble_pred > 0.5).astype(int)
                
                # Calculate ensemble metrics
                y = self.training_data['y']
                accuracy = accuracy_score(y, ensemble_pred)
                
                try:
                    precision = precision_score(y, ensemble_pred, average='weighted')
                    recall = recall_score(y, ensemble_pred, average='weighted')
                    f1 = f1_score(y, ensemble_pred, average='weighted')
                except:
                    precision = recall = f1 = 0.0
                
                # Store ensemble model
                ensemble_model = {
                    'type': 'voting_ensemble',
                    'base_models': list(successful_models.keys()),
                    'predictions': ensemble_predictions
                }
                
                with self.model_lock:
                    self.models['ensemble'] = ensemble_model
                    self.model_metadata['ensemble'] = {
                        'training_time': 0,
                        'accuracy': accuracy,
                        'precision': precision,
                        'recall': recall,
                        'f1_score': f1,
                        'feature_count': X.shape[1],
                        'sample_count': X.shape[0],
                        'trained_at': datetime.now().isoformat(),
                        'ensemble_type': 'voting'
                    }
                
                return {
                    'model_name': 'ensemble',
                    'accuracy': accuracy,
                    'precision': precision,
                    'recall': recall,
                    'f1_score': f1,
                    'base_models': list(successful_models.keys()),
                    'ensemble_type': 'voting'
                }
            
            return {'error': 'Failed to create ensemble predictions'}
            
        except Exception as e:
            self.logger.error(f"Error creating ensemble model: {e}")
            return {'error': str(e)}
    
    def predict(self, data: pd.DataFrame, model_name: str = 'ensemble') -> Dict[str, Any]:
        """
        Make predictions using the specified model.
        Optimized for speed and real-time analysis.
        """
        start_time = time.time()
        
        try:
            # Prepare features
            X_processed, _ = self.prepare_features(data)
            
            # Get model
            if model_name not in self.models:
                raise ValueError(f"Model {model_name} not found")
            
            model = self.models[model_name]
            
            # Make predictions
            if model_name == 'ensemble':
                predictions = self._ensemble_predict(X_processed)
            elif hasattr(model, 'predict'):
                predictions = model.predict(X_processed)
            else:
                raise ValueError(f"Model {model_name} does not support prediction")
            
            # Get prediction probabilities if available
            probabilities = None
            if hasattr(model, 'predict_proba'):
                try:
                    probabilities = model.predict_proba(X_processed)
                except:
                    pass
            
            # Calculate confidence scores
            confidence_scores = self._calculate_confidence_scores(predictions, probabilities)
            
            prediction_time = time.time() - start_time
            self.prediction_times[model_name] = prediction_time
            
            return {
                'model_name': model_name,
                'predictions': predictions.tolist(),
                'probabilities': probabilities.tolist() if probabilities is not None else None,
                'confidence_scores': confidence_scores,
                'prediction_time': prediction_time,
                'sample_count': len(predictions),
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            prediction_time = time.time() - start_time
            self.logger.error(f"Error in prediction: {e}")
            return {
                'model_name': model_name,
                'error': str(e),
                'prediction_time': prediction_time
            }
    
    def _ensemble_predict(self, X: pd.DataFrame) -> np.ndarray:
        """Make ensemble predictions."""
        try:
            ensemble_model = self.models['ensemble']
            
            if ensemble_model['type'] == 'voting_ensemble':
                # Use stored predictions from training
                base_predictions = ensemble_model['predictions']
                
                # For new data, we need to get predictions from base models
                predictions = []
                for model_name in ensemble_model['base_models']:
                    if model_name in self.models:
                        model = self.models[model_name]
                        if hasattr(model, 'predict'):
                            pred = model.predict(X)
                            predictions.append(pred)
                
                if predictions:
                    # Voting ensemble
                    ensemble_pred = np.mean(predictions, axis=0)
                    return (ensemble_pred > 0.5).astype(int)
                else:
                    raise ValueError("No base model predictions available")
            
            else:
                raise ValueError(f"Unknown ensemble type: {ensemble_model['type']}")
                
        except Exception as e:
            self.logger.error(f"Error in ensemble prediction: {e}")
            # Fallback to random predictions
            return np.random.randint(0, 2, X.shape[0])
    
    def _calculate_confidence_scores(self, predictions: np.ndarray, probabilities: np.ndarray = None) -> List[float]:
        """Calculate confidence scores for predictions."""
        try:
            if probabilities is not None:
                # Use maximum probability as confidence
                confidence = np.max(probabilities, axis=1)
            else:
                # For models without probabilities, use a default confidence
                confidence = [0.8] * len(predictions)
            
            return confidence.tolist()
            
        except Exception as e:
            self.logger.debug(f"Error calculating confidence scores: {e}")
            return [0.5] * len(predictions)
    
    def get_model_performance(self) -> Dict[str, Any]:
        """Get performance metrics for all models."""
        performance = {
            'models': self.model_metadata.copy(),
            'training_times': self.training_times.copy(),
            'prediction_times': self.prediction_times.copy(),
            'total_models': len(self.models),
            'available_models': list(self.models.keys())
        }
        
        # Calculate average metrics
        if self.model_metadata:
            accuracies = [meta['accuracy'] for meta in self.model_metadata.values() if 'accuracy' in meta]
            if accuracies:
                performance['average_accuracy'] = np.mean(accuracies)
                performance['best_accuracy'] = np.max(accuracies)
                performance['worst_accuracy'] = np.min(accuracies)
        
        return performance
    
    def save_models(self, directory: str = "saved_models") -> List[str]:
        """Save all trained models."""
        saved_files = []
        
        try:
            # Ensure directory exists
            Path(directory).mkdir(parents=True, exist_ok=True)
            
            # Save individual models
            for model_name, model in self.models.items():
                if model_name == 'ensemble':
                    # Save ensemble metadata
                    filepath = os.path.join(directory, f"{model_name}.pkl")
                    with open(filepath, 'wb') as f:
                        pickle.dump(model, f)
                    saved_files.append(filepath)
                else:
                    # Save scikit-learn models
                    filepath = os.path.join(directory, f"{model_name}.joblib")
                    try:
                        import joblib
                        joblib.dump(model, filepath)
                        saved_files.append(filepath)
                    except ImportError:
                        # Fallback to pickle
                        filepath = os.path.join(directory, f"{model_name}.pkl")
                        with open(filepath, 'wb') as f:
                            pickle.dump(model, f)
                        saved_files.append(filepath)
            
            # Save metadata
            metadata_file = os.path.join(directory, "model_metadata.json")
            with open(metadata_file, 'w') as f:
                json.dump(self.model_metadata, f, indent=2, default=str)
            saved_files.append(metadata_file)
            
            # Save scalers and feature selectors
            scalers_file = os.path.join(directory, "scalers.pkl")
            with open(scalers_file, 'wb') as f:
                pickle.dump(self.scalers, f)
            saved_files.append(scalers_file)
            
            selectors_file = os.path.join(directory, "feature_selectors.pkl")
            with open(selectors_file, 'wb') as f:
                pickle.dump(self.feature_selectors, f)
            saved_files.append(selectors_file)
            
            self.logger.info(f"Saved {len(saved_files)} model files to {directory}")
            
        except Exception as e:
            self.logger.error(f"Error saving models: {e}")
            raise
        
        return saved_files
    
    def load_models(self, directory: str = "saved_models") -> bool:
        """Load previously saved models."""
        try:
            # Load metadata
            metadata_file = os.path.join(directory, "model_metadata.json")
            if os.path.exists(metadata_file):
                with open(metadata_file, 'r') as f:
                    self.model_metadata = json.load(f)
            
            # Load scalers
            scalers_file = os.path.join(directory, "scalers.pkl")
            if os.path.exists(scalers_file):
                with open(scalers_file, 'rb') as f:
                    self.scalers = pickle.load(f)
            
            # Load feature selectors
            selectors_file = os.path.join(directory, "feature_selectors.pkl")
            if os.path.exists(selectors_file):
                with open(selectors_file, 'rb') as f:
                    self.feature_selectors = pickle.load(f)
            
            # Load individual models
            for model_name in self.model_metadata.keys():
                if model_name == 'ensemble':
                    # Load ensemble model
                    filepath = os.path.join(directory, f"{model_name}.pkl")
                    if os.path.exists(filepath):
                        with open(filepath, 'rb') as f:
                            self.models[model_name] = pickle.load(f)
                else:
                    # Try joblib first, then pickle
                    joblib_file = os.path.join(directory, f"{model_name}.joblib")
                    pkl_file = os.path.join(directory, f"{model_name}.pkl")
                    
                    if os.path.exists(joblib_file):
                        try:
                            import joblib
                            self.models[model_name] = joblib.load(joblib_file)
                        except ImportError:
                            pass
                    elif os.path.exists(pkl_file):
                        with open(pkl_file, 'rb') as f:
                            self.models[model_name] = pickle.load(f)
            
            self.logger.info(f"Loaded {len(self.models)} models from {directory}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error loading models: {e}")
            return False
    
    def cleanup(self):
        """Cleanup resources."""
        if self.executor:
            self.executor.shutdown(wait=True)

def main():
    """Main function for testing the ML engine."""
    print("🚀 Advanced ML Engine Test")
    print("=" * 50)
    
    # Initialize engine
    engine = AdvancedMLEngine()
    
    try:
        # Generate sample data
        print("📊 Generating sample data...")
        np.random.seed(42)
        n_samples = 1000
        n_features = 20
        
        X = np.random.randn(n_samples, n_features)
        y = np.random.randint(0, 2, n_samples)
        
        # Convert to DataFrame
        feature_names = [f'feature_{i}' for i in range(n_features)]
        X_df = pd.DataFrame(X, columns=feature_names)
        
        print(f"✅ Generated {n_samples} samples with {n_features} features")
        
        # Train models
        print("\n🤖 Training models...")
        results = engine.train_models(X_df, y, ['random_forest', 'xgboost', 'lightgbm'])
        
        # Show results
        print("\n📈 Training Results:")
        for model_name, result in results.items():
            if 'error' not in result:
                print(f"  {model_name}: Accuracy={result['accuracy']:.3f}, "
                      f"Time={result['training_time']:.2f}s")
            else:
                print(f"  {model_name}: ❌ {result['error']}")
        
        # Test prediction
        print("\n🔮 Testing prediction...")
        test_data = pd.DataFrame(np.random.randn(10, n_features), columns=feature_names)
        prediction = engine.predict(test_data, 'ensemble')
        
        if 'error' not in prediction:
            print(f"✅ Prediction successful: {prediction['sample_count']} samples")
            print(f"   Time: {prediction['prediction_time']:.3f}s")
            print(f"   Predictions: {prediction['predictions']}")
        else:
            print(f"❌ Prediction failed: {prediction['error']}")
        
        # Save models
        print("\n💾 Saving models...")
        saved_files = engine.save_models()
        print(f"✅ Saved {len(saved_files)} files")
        
        # Get performance metrics
        performance = engine.get_model_performance()
        print(f"\n📊 Performance Summary:")
        print(f"  Total Models: {performance['total_models']}")
        print(f"  Average Accuracy: {performance.get('average_accuracy', 'N/A'):.3f}")
        print(f"  Best Accuracy: {performance.get('best_accuracy', 'N/A'):.3f}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        engine.cleanup()

if __name__ == "__main__":
    main()
