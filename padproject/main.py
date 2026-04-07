import numpy as np
import pandas as pd
import argparse
import os
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from utils.dataset_generator import generate_synthetic_cybersecurity_data, save_dataset
from models.clustering import AnomalyDetectionModels, AttackDetectionModels
from utils.metrics import calculate_metrics, print_metrics, plot_metrics, plot_roc_curves, plot_pr_curves
from utils.config import load_config, get_config_value, create_directories
from utils.model_persistence import ModelPersistence
from utils.feature_importance import FeatureImportanceAnalyzer
import matplotlib.pyplot as plt
import seaborn as sns

class CybersecurityDetectionPipeline:
    """
    Main pipeline class for cybersecurity attack detection.
    """
    
    def __init__(self, config_path: str = 'config.yaml'):
        """
        Initialize the pipeline.
        
        Parameters:
        -----------
        config_path : str
            Path to configuration file
        """
        self.config = load_config(config_path)
        create_directories(self.config)
        self.model_persistence = ModelPersistence(
            get_config_value(self.config, 'persistence.models_dir', 'saved_models')
        )
        self.feature_analyzer = FeatureImportanceAnalyzer()
        
    def preprocess_data(self, df):
        """
        Preprocess the data by handling categorical features and scaling numeric features.
        
        Parameters:
        -----------
        df : pandas.DataFrame
            Input dataframe
            
        Returns:
        --------
        tuple
            (processed_features, label_encoders, scaler, feature_names)
        """
        # Create a copy of the dataframe
        df_processed = df.copy()
        
        # Drop timestamp and attack_type as they're not needed for modeling
        df_processed = df_processed.drop(['timestamp', 'attack_type'], axis=1)
        
        # Get categorical features from config
        categorical_features = get_config_value(
            self.config, 'preprocessing.categorical_features',
            ['src_ip', 'dst_ip', 'src_mac', 'dst_mac', 'protocol', 'tcp_flags']
        )
        
        label_encoders = {}
        
        for feature in categorical_features:
            if feature in df_processed.columns:
                label_encoders[feature] = LabelEncoder()
                df_processed[feature] = label_encoders[feature].fit_transform(df_processed[feature])
        
        # Ensure numeric features are finite
        numeric_features = df_processed.select_dtypes(include=[np.number]).columns
        for feature in numeric_features:
            df_processed[feature] = df_processed[feature].replace([np.inf, -np.inf], np.nan)
            df_processed[feature] = df_processed[feature].fillna(df_processed[feature].median())
        
        # Scale numeric features
        scaler = StandardScaler()
        df_processed[numeric_features] = scaler.fit_transform(df_processed[numeric_features])
        
        feature_names = df_processed.columns.tolist()
        
        return df_processed.values, label_encoders, scaler, feature_names
    
    def analyze_attack_types(self, df):
        """
        Analyze the distribution of different attack types.
        
        Parameters:
        -----------
        df : pandas.DataFrame
            Input dataframe
        """
        print("\nAttack Type Analysis:")
        print("-" * 50)
        
        # Count attack types
        attack_counts = df['attack_type'].value_counts()
        print("\nAttack Type Distribution:")
        print(attack_counts)
        
        # Plot attack type distribution
        plt.figure(figsize=(10, 6))
        sns.countplot(data=df, x='attack_type')
        plt.title('Distribution of Attack Types')
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig('plots/attack_distribution.png')
        plt.close()
    
    def evaluate_models(self, X, y, X_test, y_test, feature_names):
        """
        Evaluate multiple models and compare their performance.
        
        Parameters:
        -----------
        X : numpy.ndarray
            Training features
        y : numpy.ndarray
            Training labels
        X_test : numpy.ndarray
            Test features
        y_test : numpy.ndarray
            Test labels
        feature_names : list
            Names of features
            
        Returns:
        --------
        dict
            Results dictionary containing metrics for all models
        """
        # Initialize models with configuration
        anomaly_models = AnomalyDetectionModels(self.config)
        attack_models = AttackDetectionModels(self.config)
        
        # Dictionary to store results
        results = {}
        
        # Evaluate anomaly detection models
        print("\nEvaluating Anomaly Detection Models:")
        print("-" * 50)
        
        anomaly_methods = {
            'K-means': anomaly_models.detect_anomalies_kmeans,
            'DBSCAN': anomaly_models.detect_anomalies_dbscan,
            'Isolation Forest': anomaly_models.detect_anomalies_isolation_forest,
            'LOF': anomaly_models.detect_anomalies_lof,
            'Ensemble': anomaly_models.detect_anomalies_ensemble
        }
        
        for name, method in anomaly_methods.items():
            print(f"\nEvaluating {name}:")
            try:
                predictions = method(X_test)
                metrics = calculate_metrics(y_test, predictions)
                results[f'anomaly_{name.lower().replace(" ", "_")}'] = metrics
                print_metrics(metrics)
                plot_metrics(metrics, f'plots/anomaly_{name.lower().replace(" ", "_")}_metrics.png', name)
            except Exception as e:
                print(f"Error evaluating {name}: {e}")
        
        # Evaluate attack detection models
        print("\nEvaluating Attack Detection Models:")
        print("-" * 50)
        
        attack_methods = {
            'KNN': lambda: attack_models.detect_attacks_knn(X, y, X_test),
            'DBSCAN': lambda: attack_models.detect_attacks_dbscan(X_test),
            'Isolation Forest': lambda: attack_models.detect_attacks_isolation_forest(X_test),
            'Random Forest': lambda: attack_models.detect_attacks_random_forest(X, y),
            'LOF': lambda: attack_models.detect_attacks_lof(X_test),
            'Z-Score': lambda: attack_models.detect_attacks_zscore(X_test),
            'Ensemble': lambda: attack_models.detect_attacks_ensemble(X, y)
        }
        
        for name, method in attack_methods.items():
            print(f"\nEvaluating {name}:")
            try:
                if name == 'KNN':
                    predictions, probabilities = method()
                    metrics = calculate_metrics(y_test, predictions, probabilities)
                elif name == 'DBSCAN':
                    predictions, dbscan_metrics = method()
                    metrics = calculate_metrics(y_test, predictions)
                    metrics.update(dbscan_metrics)
                elif name == 'Random Forest':
                    predictions, probabilities, feature_importance = method()
                    metrics = calculate_metrics(y_test, predictions, probabilities)
                    # Save Random Forest model
                    self.model_persistence.save_model(
                        attack_models.rf, f'random_forest_{len(results)}',
                        attack_models.scaler, attack_models.pca, feature_names, self.config
                    )
                    # Plot feature importance
                    self._plot_feature_importance(
                        attack_models.rf, feature_importance, feature_names, name
                    )
                elif name == 'Ensemble':
                    predictions, probabilities = method()
                    metrics = calculate_metrics(y_test, predictions, probabilities)
                else:
                    predictions = method()
                    metrics = calculate_metrics(y_test, predictions)
                
                results[f'attack_{name.lower().replace(" ", "_")}'] = metrics
                print_metrics(metrics)
                plot_metrics(metrics, f'plots/attack_{name.lower().replace(" ", "_")}_metrics.png', name)
                
            except Exception as e:
                print(f"Error evaluating {name}: {e}")
        
        return results
    
    def _plot_feature_importance(self, rf_model, feature_importance, feature_names, model_name):
        """
        Plot feature importance for Random Forest model.
        
        Parameters:
        -----------
        rf_model : RandomForestClassifier
            Trained Random Forest model
        feature_importance : numpy.ndarray
            Feature importance scores
        feature_names : list
            Names of features
        model_name : str
            Name of the model
        """
        try:
            # Plot Random Forest feature importance
            rf_results = self.feature_analyzer.plot_random_forest_importance(
                rf_model, feature_names, f'plots/{model_name.lower().replace(" ", "_")}_feature_importance.png'
            )
            
            # Plot SHAP importance
            shap_results = self.feature_analyzer.plot_shap_importance(
                rf_model, rf_model.estimators_[0].tree_.value, feature_names,
                save_path=f'plots/{model_name.lower().replace(" ", "_")}_shap_importance.png'
            )
            
            # Plot permutation importance
            perm_results = self.feature_analyzer.plot_permutation_importance(
                rf_model, rf_model.estimators_[0].tree_.value, 
                [0] * len(rf_model.estimators_[0].tree_.value), feature_names,
                save_path=f'plots/{model_name.lower().replace(" ", "_")}_permutation_importance.png'
            )
            
            # Plot combined importance
            self.feature_analyzer.plot_combined_importance(
                rf_results, shap_results, perm_results, feature_names,
                save_path=f'plots/{model_name.lower().replace(" ", "_")}_combined_importance.png'
            )
            
        except Exception as e:
            print(f"Warning: Could not plot feature importance for {model_name}: {e}")
    
    def compare_models(self, results):
        """
        Compare the performance of different models with enhanced visualizations.
        
        Parameters:
        -----------
        results : dict
            Results dictionary containing metrics for all models
        """
        # Extract metrics for comparison
        metrics_to_compare = ['accuracy', 'precision', 'recall', 'f1', 'balanced_accuracy', 'mcc']
        
        # Create comparison DataFrame
        comparison_data = []
        for model_name, metrics in results.items():
            row = {'Model': model_name}
            for metric in metrics_to_compare:
                row[metric] = metrics.get(metric, 0)
            comparison_data.append(row)
        
        comparison_df = pd.DataFrame(comparison_data)
        
        # Create a figure with multiple subplots
        fig = plt.figure(figsize=(20, 15))
        
        # 1. Bar plot of basic metrics
        plt.subplot(2, 2, 1)
        x = np.arange(len(comparison_df))
        width = 0.15
        for i, metric in enumerate(metrics_to_compare):
            plt.bar(x + i*width, comparison_df[metric], width, label=metric)
        plt.xlabel('Models')
        plt.ylabel('Score')
        plt.title('Model Performance Comparison')
        plt.xticks(x + width*2.5, comparison_df['Model'], rotation=45)
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        # 2. Radar chart for each model
        plt.subplot(2, 2, 2, projection='polar')
        angles = np.linspace(0, 2*np.pi, len(metrics_to_compare), endpoint=False)
        angles = np.concatenate((angles, [angles[0]]))  # close the plot
        
        for idx, row in comparison_df.iterrows():
            values = row[metrics_to_compare].values
            values = np.concatenate((values, [values[0]]))  # close the plot
            plt.plot(angles, values, 'o-', linewidth=2, label=row['Model'])
            plt.fill(angles, values, alpha=0.25)
        
        plt.xticks(angles[:-1], metrics_to_compare)
        plt.title('Model Performance Radar Chart')
        plt.legend(bbox_to_anchor=(1.3, 0.5))
        
        # 3. Heatmap of model performance
        plt.subplot(2, 2, 3)
        metrics_matrix = comparison_df[metrics_to_compare].values
        sns.heatmap(metrics_matrix, 
                    annot=True, 
                    fmt='.3f',
                    xticklabels=metrics_to_compare,
                    yticklabels=comparison_df['Model'],
                    cmap='YlOrRd')
        plt.title('Model Performance Heatmap')
        
        # 4. Box plot of metrics distribution
        plt.subplot(2, 2, 4)
        metrics_data = []
        labels = []
        for metric in metrics_to_compare:
            metrics_data.append(comparison_df[metric].values)
            labels.extend([metric] * len(comparison_df))
        
        plt.boxplot(metrics_data, labels=metrics_to_compare)
        plt.title('Metrics Distribution')
        plt.ylabel('Score')
        plt.grid(True, alpha=0.3)
        
        # Adjust layout and save
        plt.tight_layout()
        plt.savefig('plots/model_comparison.png', bbox_inches='tight', dpi=300)
        plt.close()
        
        # Print comparison table with additional statistics
        print("\nModel Performance Comparison:")
        print("-" * 80)
        print(comparison_df.to_string(index=False))
        
        # Print additional statistics
        print("\nAdditional Statistics:")
        print("-" * 80)
        for metric in metrics_to_compare:
            print(f"\n{metric.upper()} Statistics:")
            print(f"Mean: {comparison_df[metric].mean():.4f}")
            print(f"Std: {comparison_df[metric].std():.4f}")
            print(f"Best Model: {comparison_df.loc[comparison_df[metric].idxmax(), 'Model']} ({comparison_df[metric].max():.4f})")
            print(f"Worst Model: {comparison_df.loc[comparison_df[metric].idxmin(), 'Model']} ({comparison_df[metric].min():.4f})")
    
    def generate_curves(self, results):
        """
        Generate ROC and Precision-Recall curves for all models.
        
        Parameters:
        -----------
        results : dict
            Results dictionary containing metrics for all models
        """
        # Filter results to only include models with probability outputs
        proba_results = {}
        for model_name, metrics in results.items():
            if 'roc_curve' in metrics:
                proba_results[model_name] = metrics
        
        if proba_results:
            # Plot ROC curves
            plot_roc_curves(proba_results, 'plots/roc_curves.png')
            
            # Plot PR curves
            plot_pr_curves(proba_results, 'plots/pr_curves.png')
        else:
            print("No models with probability outputs found for ROC/PR curves.")
    
    def run_pipeline(self, n_samples=None, attack_ratio=None, save_models=True):
        """
        Run the complete cybersecurity detection pipeline.
        
        Parameters:
        -----------
        n_samples : int, optional
            Number of samples to generate
        attack_ratio : float, optional
            Ratio of attack samples
        save_models : bool
            Whether to save trained models
        """
        # Use config values if not specified
        if n_samples is None:
            n_samples = get_config_value(self.config, 'dataset.n_samples', 10000)
        if attack_ratio is None:
            attack_ratio = get_config_value(self.config, 'dataset.attack_ratio', 0.2)
        
        # Generate synthetic dataset
        print("Generating synthetic cybersecurity dataset...")
        df = generate_synthetic_cybersecurity_data(n_samples=n_samples, attack_ratio=attack_ratio)
        
        # Save dataset
        save_dataset(df)
        
        # Analyze attack types
        self.analyze_attack_types(df)
        
        # Prepare data for modeling
        X, label_encoders, scaler, feature_names = self.preprocess_data(df)
        y = (df['attack_type'] != 'normal').astype(int).values
        
        # Split data
        test_size = get_config_value(self.config, 'dataset.test_size', 0.2)
        random_state = get_config_value(self.config, 'dataset.random_state', 42)
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state
        )
        
        # Evaluate models
        results = self.evaluate_models(X_train, y_train, X_test, y_test, feature_names)
        
        # Compare models
        self.compare_models(results)
        
        # Generate curves
        self.generate_curves(results)
        
        # Save ensemble model if available
        if save_models and 'attack_ensemble' in results:
            try:
                # Get ensemble models
                anomaly_models = AnomalyDetectionModels(self.config)
                attack_models = AttackDetectionModels(self.config)
                
                ensemble_models = {
                    'anomaly_models': anomaly_models,
                    'attack_models': attack_models,
                    'scaler': scaler,
                    'feature_names': feature_names
                }
                
                self.model_persistence.save_ensemble_model(
                    ensemble_models, 'cybersecurity_detection', 
                    config=self.config
                )
            except Exception as e:
                print(f"Warning: Could not save ensemble model: {e}")
        
        print("\nAnalysis complete! Check the 'plots' directory for visualizations.")
        print("Check the 'saved_models' directory for trained models.")
        
        return results

def main():
    """
    Main function with command line interface.
    """
    parser = argparse.ArgumentParser(description='Cybersecurity Attack Detection System')
    parser.add_argument('--config', type=str, default='config.yaml',
                       help='Path to configuration file')
    parser.add_argument('--n_samples', type=int, default=None,
                       help='Number of samples to generate')
    parser.add_argument('--attack_ratio', type=float, default=None,
                       help='Ratio of attack samples')
    parser.add_argument('--model', type=str, default=None,
                       help='Specific model to evaluate (optional)')
    parser.add_argument('--save_models', action='store_true', default=True,
                       help='Save trained models')
    parser.add_argument('--list_models', action='store_true',
                       help='List saved models')
    parser.add_argument('--load_model', type=str, default=None,
                       help='Load a specific saved model')
    
    args = parser.parse_args()
    
    try:
        # Initialize pipeline
        pipeline = CybersecurityDetectionPipeline(args.config)
        
        # Handle different modes
        if args.list_models:
            models = pipeline.model_persistence.list_saved_models()
            if models:
                print("Saved models:")
                for model in models:
                    info = pipeline.model_persistence.get_model_info(model)
                    print(f"  - {model}: {info.get('model_type', 'Unknown')} "
                          f"({info.get('file_size_mb', 0)} MB)")
            else:
                print("No saved models found.")
            return
        
        if args.load_model:
            try:
                model, scaler, pca, feature_names, config = pipeline.model_persistence.load_model(args.load_model)
                print(f"Successfully loaded model: {args.load_model}")
                print(f"Model type: {type(model).__name__}")
                print(f"Feature names: {feature_names[:5]}..." if feature_names else "No feature names")
            except Exception as e:
                print(f"Error loading model: {e}")
            return
        
        # Run the pipeline
        results = pipeline.run_pipeline(
            n_samples=args.n_samples,
            attack_ratio=args.attack_ratio,
            save_models=args.save_models
        )
        
    except Exception as e:
        print(f"Error running pipeline: {e}")
        raise

if __name__ == "__main__":
    main() 