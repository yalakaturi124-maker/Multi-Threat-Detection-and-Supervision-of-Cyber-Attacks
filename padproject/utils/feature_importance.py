import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import shap
from sklearn.inspection import permutation_importance
from sklearn.ensemble import RandomForestClassifier
from typing import List, Optional, Tuple

class FeatureImportanceAnalyzer:
    """
    Utility class for analyzing and visualizing feature importance.
    """
    
    def __init__(self):
        """
        Initialize FeatureImportanceAnalyzer.
        """
        pass
    
    def plot_permutation_importance(self, model, X, y, feature_names: List[str] = None,
                                   n_repeats: int = 10, random_state: int = 42,
                                   save_path: Optional[str] = None) -> dict:
        """
        Calculate and plot permutation importance.
        
        Parameters:
        -----------
        model : estimator
            Fitted estimator
        X : array-like
            Training data
        y : array-like
            Target values
        feature_names : list, optional
            Names of features
        n_repeats : int
            Number of times to permute each feature
        random_state : int
            Random state for reproducibility
        save_path : str, optional
            Path to save the plot
            
        Returns:
        --------
        dict
            Permutation importance results
        """
        # Calculate permutation importance
        result = permutation_importance(
            model, X, y, n_repeats=n_repeats, random_state=random_state
        )
        
        # Get feature names
        if feature_names is None:
            feature_names = [f"Feature_{i}" for i in range(X.shape[1])]
        
        # Sort features by importance
        sorted_idx = result.importances_mean.argsort()
        
        # Create plot
        fig, ax = plt.subplots(figsize=(12, 8))
        
        # Plot permutation importance
        y_pos = np.arange(len(sorted_idx))
        ax.boxplot(
            result.importances[sorted_idx].T,
            labels=[feature_names[i] for i in sorted_idx],
            vert=False
        )
        
        ax.set_title("Permutation Importance")
        ax.set_xlabel("Importance")
        ax.set_ylabel("Features")
        
        # Add mean importance values
        for i, (mean, std) in enumerate(zip(result.importances_mean[sorted_idx], 
                                           result.importances_std[sorted_idx])):
            ax.text(mean + 0.01, i, f'{mean:.3f}', va='center', fontsize=10)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, bbox_inches='tight', dpi=300)
        
        plt.show()
        
        # Return results
        importance_results = {
            'importances_mean': result.importances_mean,
            'importances_std': result.importances_std,
            'importances': result.importances,
            'feature_names': feature_names,
            'sorted_idx': sorted_idx
        }
        
        return importance_results
    
    def plot_shap_importance(self, model, X, feature_names: List[str] = None,
                            max_display: int = 20, save_path: Optional[str] = None) -> dict:
        """
        Calculate and plot SHAP importance.
        
        Parameters:
        -----------
        model : estimator
            Fitted estimator (must be compatible with SHAP)
        X : array-like
            Data to explain
        feature_names : list, optional
            Names of features
        max_display : int
            Maximum number of features to display
        save_path : str, optional
            Path to save the plot
            
        Returns:
        --------
        dict
            SHAP importance results
        """
        try:
            # Create SHAP explainer
            if hasattr(model, 'predict_proba'):
                explainer = shap.TreeExplainer(model)
            else:
                explainer = shap.Explainer(model, X)
            
            # Calculate SHAP values
            shap_values = explainer.shap_values(X)
            
            # Handle different output formats
            if isinstance(shap_values, list):
                shap_values = shap_values[1] if len(shap_values) > 1 else shap_values[0]
            
            # Get feature names
            if feature_names is None:
                feature_names = [f"Feature_{i}" for i in range(X.shape[1])]
            
            # Create SHAP summary plot
            plt.figure(figsize=(12, 8))
            shap.summary_plot(
                shap_values, X, 
                feature_names=feature_names,
                max_display=max_display,
                show=False
            )
            
            plt.tight_layout()
            
            if save_path:
                plt.savefig(save_path, bbox_inches='tight', dpi=300)
            
            plt.show()
            
            # Calculate mean absolute SHAP values for feature importance
            mean_abs_shap = np.mean(np.abs(shap_values), axis=0)
            sorted_idx = np.argsort(mean_abs_shap)[::-1]
            
            # Return results
            shap_results = {
                'shap_values': shap_values,
                'mean_abs_shap': mean_abs_shap,
                'feature_names': feature_names,
                'sorted_idx': sorted_idx
            }
            
            return shap_results
            
        except Exception as e:
            print(f"Warning: Could not calculate SHAP importance: {e}")
            return {}
    
    def plot_random_forest_importance(self, rf_model: RandomForestClassifier, 
                                    feature_names: List[str] = None,
                                    save_path: Optional[str] = None) -> dict:
        """
        Plot Random Forest feature importance.
        
        Parameters:
        -----------
        rf_model : RandomForestClassifier
            Fitted Random Forest model
        feature_names : list, optional
            Names of features
        save_path : str, optional
            Path to save the plot
            
        Returns:
        --------
        dict
            Random Forest importance results
        """
        # Get feature importance
        importances = rf_model.feature_importances_
        
        # Get feature names
        if feature_names is None:
            feature_names = [f"Feature_{i}" for i in range(len(importances))]
        
        # Sort features by importance
        sorted_idx = np.argsort(importances)[::-1]
        
        # Create plot
        fig, ax = plt.subplots(figsize=(12, 8))
        
        # Plot feature importance
        y_pos = np.arange(len(sorted_idx))
        bars = ax.barh(y_pos, importances[sorted_idx])
        
        # Customize plot
        ax.set_yticks(y_pos)
        ax.set_yticklabels([feature_names[i] for i in sorted_idx])
        ax.set_xlabel('Feature Importance')
        ax.set_title('Random Forest Feature Importance')
        ax.invert_yaxis()  # Display most important features at the top
        
        # Add value labels on bars
        for i, bar in enumerate(bars):
            width = bar.get_width()
            ax.text(width + 0.01, bar.get_y() + bar.get_height()/2,
                   f'{width:.3f}', ha='left', va='center', fontsize=10)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, bbox_inches='tight', dpi=300)
        
        plt.show()
        
        # Return results
        rf_results = {
            'importances': importances,
            'feature_names': feature_names,
            'sorted_idx': sorted_idx
        }
        
        return rf_results
    
    def plot_combined_importance(self, rf_importance: dict, shap_importance: dict,
                                permutation_importance: dict, feature_names: List[str] = None,
                                save_path: Optional[str] = None) -> None:
        """
        Plot combined feature importance from multiple methods.
        
        Parameters:
        -----------
        rf_importance : dict
            Random Forest importance results
        shap_importance : dict
            SHAP importance results
        permutation_importance : dict
            Permutation importance results
        feature_names : list, optional
            Names of features
        save_path : str, optional
            Path to save the plot
        """
        # Get feature names
        if feature_names is None:
            if rf_importance:
                feature_names = rf_importance['feature_names']
            elif shap_importance:
                feature_names = shap_importance['feature_names']
            elif permutation_importance:
                feature_names = permutation_importance['feature_names']
            else:
                return
        
        # Create combined plot
        fig, axes = plt.subplots(2, 2, figsize=(20, 16))
        
        # 1. Random Forest Importance
        if rf_importance:
            ax1 = axes[0, 0]
            sorted_idx = rf_importance['sorted_idx']
            importances = rf_importance['importances']
            
            bars = ax1.barh(range(len(sorted_idx)), importances[sorted_idx])
            ax1.set_yticks(range(len(sorted_idx)))
            ax1.set_yticklabels([feature_names[i] for i in sorted_idx])
            ax1.set_xlabel('Importance')
            ax1.set_title('Random Forest Feature Importance')
            ax1.invert_yaxis()
        
        # 2. SHAP Importance
        if shap_importance:
            ax2 = axes[0, 1]
            sorted_idx = shap_importance['sorted_idx']
            mean_abs_shap = shap_importance['mean_abs_shap']
            
            bars = ax2.barh(range(len(sorted_idx)), mean_abs_shap[sorted_idx])
            ax2.set_yticks(range(len(sorted_idx)))
            ax2.set_yticklabels([feature_names[i] for i in sorted_idx])
            ax2.set_xlabel('Mean |SHAP|')
            ax2.set_title('SHAP Feature Importance')
            ax2.invert_yaxis()
        
        # 3. Permutation Importance
        if permutation_importance:
            ax3 = axes[1, 0]
            sorted_idx = permutation_importance['sorted_idx']
            importances_mean = permutation_importance['importances_mean']
            
            bars = ax3.barh(range(len(sorted_idx)), importances_mean[sorted_idx])
            ax3.set_yticks(range(len(sorted_idx)))
            ax3.set_yticklabels([feature_names[i] for i in sorted_idx])
            ax3.set_xlabel('Importance')
            ax3.set_title('Permutation Feature Importance')
            ax3.invert_yaxis()
        
        # 4. Comparison of methods
        ax4 = axes[1, 1]
        
        # Normalize importance scores for comparison
        methods = []
        scores = []
        labels = []
        
        if rf_importance:
            rf_scores = rf_importance['importances'] / np.max(rf_importance['importances'])
            methods.append('RF')
            scores.append(rf_scores)
            labels.extend([f'RF_{i}' for i in range(len(rf_scores))])
        
        if shap_importance:
            shap_scores = shap_importance['mean_abs_shap'] / np.max(shap_importance['mean_abs_shap'])
            methods.append('SHAP')
            scores.append(shap_scores)
            labels.extend([f'SHAP_{i}' for i in range(len(shap_scores))])
        
        if permutation_importance:
            perm_scores = permutation_importance['importances_mean'] / np.max(permutation_importance['importances_mean'])
            methods.append('Perm')
            scores.append(perm_scores)
            labels.extend([f'Perm_{i}' for i in range(len(perm_scores))])
        
        # Create comparison heatmap
        if scores:
            scores_array = np.array(scores).T
            im = ax4.imshow(scores_array, cmap='YlOrRd', aspect='auto')
            ax4.set_xticks(range(len(methods)))
            ax4.set_xticklabels(methods)
            ax4.set_yticks(range(len(feature_names)))
            ax4.set_yticklabels(feature_names)
            ax4.set_title('Feature Importance Comparison')
            
            # Add colorbar
            cbar = plt.colorbar(im, ax=ax4)
            cbar.set_label('Normalized Importance')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, bbox_inches='tight', dpi=300)
        
        plt.show()
    
    def get_top_features(self, importance_results: dict, top_k: int = 10) -> List[Tuple[str, float]]:
        """
        Get top-k most important features.
        
        Parameters:
        -----------
        importance_results : dict
            Importance results from any method
        top_k : int
            Number of top features to return
            
        Returns:
        --------
        list
            List of (feature_name, importance_score) tuples
        """
        if not importance_results:
            return []
        
        # Extract importance scores and feature names
        if 'importances' in importance_results:
            importances = importance_results['importances']
        elif 'mean_abs_shap' in importance_results:
            importances = importance_results['mean_abs_shap']
        elif 'importances_mean' in importance_results:
            importances = importance_results['importances_mean']
        else:
            return []
        
        feature_names = importance_results.get('feature_names', [])
        
        # Get top-k features
        top_indices = np.argsort(importances)[::-1][:top_k]
        
        top_features = []
        for idx in top_indices:
            feature_name = feature_names[idx] if idx < len(feature_names) else f"Feature_{idx}"
            importance_score = importances[idx]
            top_features.append((feature_name, importance_score))
        
        return top_features
