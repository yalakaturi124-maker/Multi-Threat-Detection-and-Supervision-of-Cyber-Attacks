import numpy as np
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.metrics import confusion_matrix, roc_auc_score, average_precision_score
from sklearn.metrics import precision_recall_curve, roc_curve
from sklearn.metrics import matthews_corrcoef, balanced_accuracy_score
from sklearn.metrics import classification_report, precision_recall_fscore_support
import matplotlib.pyplot as plt
import seaborn as sns

def calculate_metrics(y_true, y_pred, y_proba=None):
    """
    Calculate comprehensive classification metrics including ROC-AUC, PR-AUC, and MCC.
    
    Parameters:
    -----------
    y_true : array-like
        True labels
    y_pred : array-like
        Predicted labels
    y_proba : array-like, optional
        Predicted probabilities for ROC and PR curves
        
    Returns:
    --------
    dict
        Dictionary containing various metrics
    """
    # Convert inputs to numpy arrays if they aren't already
    y_true = np.array(y_true)
    y_pred = np.array(y_pred)
    
    # Calculate confusion matrix
    conf_matrix = confusion_matrix(y_true, y_pred)
    
    # Calculate basic metrics
    metrics = {
        'accuracy': accuracy_score(y_true, y_pred),
        'precision': precision_score(y_true, y_pred, average='weighted', zero_division=0),
        'recall': recall_score(y_true, y_pred, average='weighted', zero_division=0),
        'f1': f1_score(y_true, y_pred, average='weighted', zero_division=0),
        'balanced_accuracy': balanced_accuracy_score(y_true, y_pred),
        'mcc': matthews_corrcoef(y_true, y_pred),
        'confusion_matrix': conf_matrix,
        'misclassified': np.sum(conf_matrix) - np.sum(np.diag(conf_matrix)),
        'true_positives': conf_matrix[1, 1] if conf_matrix.shape == (2, 2) else np.sum(np.diag(conf_matrix[1:, 1:])),
        'true_negatives': conf_matrix[0, 0] if conf_matrix.shape == (2, 2) else conf_matrix[0, 0],
        'false_positives': np.sum(conf_matrix[0, 1:]) if conf_matrix.shape[0] > 2 else conf_matrix[0, 1],
        'false_negatives': np.sum(conf_matrix[1:, 0]) if conf_matrix.shape[1] > 2 else conf_matrix[1, 0],
        'classification_report': classification_report(y_true, y_pred, zero_division=0)
    }
    
    # Calculate per-class metrics
    if len(np.unique(y_true)) > 2:
        # Multi-class scenario
        precision_per_class, recall_per_class, f1_per_class, support_per_class = precision_recall_fscore_support(
            y_true, y_pred, average=None, zero_division=0
        )
        metrics['per_class'] = {
            'precision': precision_per_class,
            'recall': recall_per_class,
            'f1': f1_per_class,
            'support': support_per_class
        }
    
    # Calculate ROC-AUC and PR-AUC if probabilities are available
    if y_proba is not None:
        try:
            # Handle binary and multi-class cases
            if len(np.unique(y_true)) == 2:
                # Binary classification
                metrics['roc_auc'] = roc_auc_score(y_true, y_proba[:, 1])
                metrics['average_precision'] = average_precision_score(y_true, y_proba[:, 1])
                
                # Calculate ROC curve
                fpr, tpr, _ = roc_curve(y_true, y_proba[:, 1])
                metrics['roc_curve'] = {'fpr': fpr, 'tpr': tpr}
                
                # Calculate PR curve
                precision, recall, _ = precision_recall_curve(y_true, y_proba[:, 1])
                metrics['pr_curve'] = {'precision': precision, 'recall': recall}
            else:
                # Multi-class classification
                metrics['roc_auc'] = roc_auc_score(y_true, y_proba, multi_class='ovr', average='weighted')
                metrics['average_precision'] = average_precision_score(y_true, y_proba, average='weighted')
        except Exception as e:
            print(f"Warning: Could not calculate ROC-AUC/PR-AUC: {e}")
    
    return metrics

def plot_metrics(metrics, save_path=None, model_name="Model"):
    """
    Plot comprehensive evaluation metrics including ROC and PR curves.
    
    Parameters:
    -----------
    metrics : dict
        Dictionary containing various metrics
    save_path : str, optional
        Path to save the plots
    model_name : str
        Name of the model for plot titles
    """
    # Create figure with subplots
    fig = plt.figure(figsize=(20, 15))
    
    # 1. Confusion Matrix
    plt.subplot(3, 3, 1)
    sns.heatmap(metrics['confusion_matrix'], annot=True, fmt='d', cmap='Blues')
    plt.title(f'{model_name} - Confusion Matrix')
    plt.xlabel('Predicted')
    plt.ylabel('True')
    
    # 2. Basic Metrics Bar Chart
    plt.subplot(3, 3, 2)
    basic_metrics = ['accuracy', 'precision', 'recall', 'f1', 'balanced_accuracy', 'mcc']
    values = [metrics.get(m, 0) for m in basic_metrics]
    bars = plt.bar(basic_metrics, values)
    plt.title(f'{model_name} - Basic Metrics')
    plt.xticks(rotation=45)
    plt.ylim(0, 1)
    
    # Add value labels on top of bars
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.3f}',
                ha='center', va='bottom')
    
    # 3. Detailed Classification Metrics
    plt.subplot(3, 3, 3)
    detailed_metrics = ['true_positives', 'true_negatives', 'false_positives', 'false_negatives']
    values = [metrics.get(m, 0) for m in detailed_metrics]
    bars = plt.bar(detailed_metrics, values)
    plt.title(f'{model_name} - Detailed Classification Metrics')
    plt.xticks(rotation=45)
    
    # Add value labels on top of bars
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height)}',
                ha='center', va='bottom')
    
    # 4. Classification Distribution
    plt.subplot(3, 3, 4)
    plt.pie([metrics['misclassified'], np.sum(metrics['confusion_matrix']) - metrics['misclassified']],
            labels=['Misclassified', 'Correctly Classified'],
            autopct='%1.1f%%',
            colors=['red', 'green'])
    plt.title(f'{model_name} - Classification Accuracy Distribution')
    
    # 5. ROC Curve (if available)
    if 'roc_curve' in metrics:
        plt.subplot(3, 3, 5)
        plt.plot(metrics['roc_curve']['fpr'], metrics['roc_curve']['tpr'], linewidth=2)
        plt.plot([0, 1], [0, 1], 'k--', alpha=0.5)
        plt.title(f'{model_name} - ROC Curve (AUC = {metrics.get("roc_auc", "N/A"):.3f})')
        plt.xlabel('False Positive Rate')
        plt.ylabel('True Positive Rate')
        plt.grid(True, alpha=0.3)
    
    # 6. Precision-Recall Curve (if available)
    if 'pr_curve' in metrics:
        plt.subplot(3, 3, 6)
        plt.plot(metrics['pr_curve']['recall'], metrics['pr_curve']['precision'], linewidth=2)
        plt.title(f'{model_name} - Precision-Recall Curve (AP = {metrics.get("average_precision", "N/A"):.3f})')
        plt.xlabel('Recall')
        plt.ylabel('Precision')
        plt.grid(True, alpha=0.3)
    
    # 7. Per-class metrics (if available)
    if 'per_class' in metrics:
        plt.subplot(3, 3, 7)
        classes = range(len(metrics['per_class']['precision']))
        x = np.arange(len(classes))
        width = 0.25
        
        plt.bar(x - width, metrics['per_class']['precision'], width, label='Precision', alpha=0.8)
        plt.bar(x, metrics['per_class']['recall'], width, label='Recall', alpha=0.8)
        plt.bar(x + width, metrics['per_class']['f1'], width, label='F1', alpha=0.8)
        
        plt.xlabel('Class')
        plt.ylabel('Score')
        plt.title(f'{model_name} - Per-Class Metrics')
        plt.xticks(x, classes)
        plt.legend()
        plt.grid(True, alpha=0.3)
    
    # 8. Metrics Comparison
    plt.subplot(3, 3, 8)
    comparison_metrics = ['accuracy', 'precision', 'recall', 'f1', 'balanced_accuracy', 'mcc']
    comparison_values = [metrics.get(m, 0) for m in comparison_metrics]
    
    colors = ['green' if v > 0.8 else 'orange' if v > 0.6 else 'red' for v in comparison_values]
    bars = plt.bar(comparison_metrics, comparison_values, color=colors)
    plt.title(f'{model_name} - Metrics Overview')
    plt.xticks(rotation=45)
    plt.ylim(0, 1)
    
    # Add value labels
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.3f}',
                ha='center', va='bottom')
    
    # 9. Performance Summary
    plt.subplot(3, 3, 9)
    summary_text = f"""
    Model: {model_name}
    
    Overall Performance:
    - Accuracy: {metrics.get('accuracy', 0):.3f}
    - F1 Score: {metrics.get('f1', 0):.3f}
    - MCC: {metrics.get('mcc', 0):.3f}
    
    Detection Metrics:
    - ROC AUC: {metrics.get('roc_auc', 'N/A')}
    - PR AUC: {metrics.get('average_precision', 'N/A')}
    
    Classification:
    - TP: {metrics.get('true_positives', 0)}
    - TN: {metrics.get('true_negatives', 0)}
    - FP: {metrics.get('false_positives', 0)}
    - FN: {metrics.get('false_negatives', 0)}
    """
    
    plt.text(0.1, 0.5, summary_text, transform=plt.gca().transAxes, 
             fontsize=10, verticalalignment='center',
             bbox=dict(boxstyle="round,pad=0.3", facecolor="lightgray", alpha=0.8))
    plt.axis('off')
    plt.title(f'{model_name} - Performance Summary')
    
    # Add model-specific visualizations if available
    if 'dbscan' in save_path.lower():
        # Create a new figure for DBSCAN-specific visualizations
        fig_dbscan = plt.figure(figsize=(15, 10))
        
        # Plot cluster sizes distribution
        plt.subplot(2, 2, 1)
        unique_labels, counts = np.unique(metrics['confusion_matrix'], return_counts=True)
        plt.bar(unique_labels, counts)
        plt.title('Cluster Size Distribution')
        plt.xlabel('Cluster Label')
        plt.ylabel('Number of Points')
        
        # Plot noise points vs. clustered points
        plt.subplot(2, 2, 2)
        noise_points = metrics['false_positives'] + metrics['false_negatives']
        clustered_points = metrics['true_positives'] + metrics['true_negatives']
        plt.pie([noise_points, clustered_points],
                labels=['Noise Points', 'Clustered Points'],
                autopct='%1.1f%%',
                colors=['red', 'blue'])
        plt.title('DBSCAN Clustering Distribution')
        
        # Plot feature importance (if available)
        if 'feature_importance' in metrics:
            plt.subplot(2, 2, 3)
            plt.bar(range(len(metrics['feature_importance'])), metrics['feature_importance'])
            plt.title('Feature Importance')
            plt.xlabel('Feature Index')
            plt.ylabel('Importance Score')
        
        # Plot silhouette scores (if available)
        if 'silhouette_scores' in metrics:
            plt.subplot(2, 2, 4)
            plt.plot(metrics['silhouette_scores'])
            plt.title('Silhouette Scores')
            plt.xlabel('Sample Index')
            plt.ylabel('Silhouette Score')
        
        # Save DBSCAN-specific plots
        dbscan_save_path = save_path.replace('.png', '_dbscan_details.png')
        plt.tight_layout()
        plt.savefig(dbscan_save_path, bbox_inches='tight', dpi=300)
        plt.close()
    
    # Adjust layout and save main plot
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, bbox_inches='tight', dpi=300)
    plt.close()

def print_metrics(metrics):
    """
    Print the calculated metrics in a formatted way.
    
    Parameters:
    -----------
    metrics : dict
        Dictionary containing various metrics
    """
    print("\nAttack Detection Evaluation Metrics:")
    print("-" * 50)
    print(f"Accuracy: {metrics.get('accuracy', 0):.4f}")
    print(f"Precision: {metrics.get('precision', 0):.4f}")
    print(f"Recall: {metrics.get('recall', 0):.4f}")
    print(f"F1 Score: {metrics.get('f1', 0):.4f}")
    print(f"Balanced Accuracy: {metrics.get('balanced_accuracy', 0):.4f}")
    print(f"Matthews Correlation Coefficient: {metrics.get('mcc', 0):.4f}")
    
    if 'roc_auc' in metrics:
        print(f"ROC AUC: {metrics['roc_auc']:.4f}")
    if 'average_precision' in metrics:
        print(f"Average Precision: {metrics['average_precision']:.4f}")
    
    # Print confusion matrix
    print("\nConfusion Matrix:")
    print(metrics['confusion_matrix'])
    
    print(f"\nMisclassified Values: {metrics['misclassified']}")
    print("\nDetailed Classification:")
    print(f"True Positives (Correctly identified attacks): {metrics['true_positives']}")
    print(f"True Negatives (Correctly identified normal): {metrics['true_negatives']}")
    print(f"False Positives (Normal traffic classified as attack): {metrics['false_positives']}")
    print(f"False Negatives (Attack traffic classified as normal): {metrics['false_negatives']}")
    
    # Print per-class metrics if available
    if 'per_class' in metrics:
        print("\nPer-Class Metrics:")
        print("-" * 30)
        for i in range(len(metrics['per_class']['precision'])):
            print(f"Class {i}:")
            print(f"  Precision: {metrics['per_class']['precision'][i]:.4f}")
            print(f"  Recall: {metrics['per_class']['recall'][i]:.4f}")
            print(f"  F1: {metrics['per_class']['f1'][i]:.4f}")
            print(f"  Support: {metrics['per_class']['support'][i]}")
    
    # Print classification report if available
    if 'classification_report' in metrics:
        print("\nClassification Report:")
        print(metrics['classification_report'])

def plot_roc_curves(results, save_path='plots/roc_curves.png'):
    """
    Plot ROC curves for all models in a single figure.
    
    Parameters:
    -----------
    results : dict
        Dictionary containing results from all models
    save_path : str
        Path to save the plot
    """
    plt.figure(figsize=(12, 8))
    
    for model_name, metrics in results.items():
        if 'roc_curve' in metrics:
            plt.plot(metrics['roc_curve']['fpr'], metrics['roc_curve']['tpr'], 
                    linewidth=2, label=f'{model_name} (AUC = {metrics.get("roc_auc", "N/A"):.3f})')
    
    plt.plot([0, 1], [0, 1], 'k--', alpha=0.5, label='Random Classifier')
    plt.xlabel('False Positive Rate')
    plt.ylabel('True Positive Rate')
    plt.title('ROC Curves Comparison')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, bbox_inches='tight', dpi=300)
    plt.close()

def plot_pr_curves(results, save_path='plots/pr_curves.png'):
    """
    Plot Precision-Recall curves for all models in a single figure.
    
    Parameters:
    -----------
    results : dict
        Dictionary containing results from all models
    save_path : str
        Path to save the plot
    """
    plt.figure(figsize=(12, 8))
    
    for model_name, metrics in results.items():
        if 'pr_curve' in metrics:
            plt.plot(metrics['pr_curve']['recall'], metrics['pr_curve']['precision'], 
                    linewidth=2, label=f'{model_name} (AP = {metrics.get("average_precision", "N/A"):.3f})')
    
    plt.xlabel('Recall')
    plt.ylabel('Precision')
    plt.title('Precision-Recall Curves Comparison')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, bbox_inches='tight', dpi=300)
    plt.close() 