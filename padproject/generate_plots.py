#!/usr/bin/env python3
"""
Generate sample plots for the cybersecurity detection system website.
"""

import os
import sys
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

def generate_sample_plots():
    """Generate sample plots for the website."""
    print("🎨 Generating sample plots for the website...")
    
    # Create plots directory if it doesn't exist
    plots_dir = Path("plots")
    plots_dir.mkdir(exist_ok=True)
    
    # Set style
    plt.style.use('default')
    sns.set_palette("husl")
    
    # 1. Model Performance Comparison
    print("   Creating Model Performance Comparison...")
    models = ['Random Forest', 'KNN', 'Isolation Forest', 'DBSCAN', 'Ensemble']
    accuracy = [0.95, 0.92, 0.87, 0.78, 0.97]
    precision = [0.94, 0.91, 0.86, 0.77, 0.96]
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    
    # Accuracy plot
    bars1 = ax1.bar(models, accuracy, color=['#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6'])
    ax1.set_title('Model Accuracy Comparison', fontsize=14, fontweight='bold')
    ax1.set_ylabel('Accuracy Score')
    ax1.set_ylim(0, 1)
    for bar in bars1:
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                f'{height:.2f}', ha='center', va='bottom')
    
    # Precision plot
    bars2 = ax2.bar(models, precision, color=['#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6'])
    ax2.set_title('Model Precision Comparison', fontsize=14, fontweight='bold')
    ax2.set_ylabel('Precision Score')
    ax2.set_ylim(0, 1)
    for bar in bars2:
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                f'{height:.2f}', ha='center', va='bottom')
    
    plt.tight_layout()
    plt.savefig(plots_dir / 'model_comparison.png', dpi=150, bbox_inches='tight')
    plt.close()
    
    # 2. Attack Distribution
    print("   Creating Attack Distribution...")
    attack_types = ['DoS', 'DDoS', 'PortScan', 'Probe', 'SQL_Injection', 'XSS', 'Brute_Force']
    attack_counts = [150, 120, 200, 180, 90, 85, 75]
    
    plt.figure(figsize=(12, 8))
    colors = plt.cm.Set3(np.linspace(0, 1, len(attack_types)))
    plt.pie(attack_counts, labels=attack_types, autopct='%1.1f%%', colors=colors, startangle=90)
    plt.title('Cybersecurity Attack Distribution', fontsize=16, fontweight='bold')
    plt.axis('equal')
    plt.savefig(plots_dir / 'attack_distribution.png', dpi=150, bbox_inches='tight')
    plt.close()
    
    # 3. Performance Metrics Over Time
    print("   Creating Performance Metrics Over Time...")
    time_points = np.arange(0, 24, 2)
    cpu_usage = np.random.normal(45, 15, len(time_points))
    memory_usage = np.random.normal(60, 10, len(time_points))
    response_time = np.random.normal(0.8, 0.3, len(time_points))
    
    fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(12, 10))
    
    # CPU Usage
    ax1.plot(time_points, cpu_usage, 'o-', color='#e74c3c', linewidth=2, markersize=6)
    ax1.set_title('CPU Usage Over Time', fontsize=12, fontweight='bold')
    ax1.set_ylabel('CPU Usage (%)')
    ax1.grid(True, alpha=0.3)
    
    # Memory Usage
    ax2.plot(time_points, memory_usage, 's-', color='#3498db', linewidth=2, markersize=6)
    ax2.set_title('Memory Usage Over Time', fontsize=12, fontweight='bold')
    ax2.set_ylabel('Memory Usage (%)')
    ax2.grid(True, alpha=0.3)
    
    # Response Time
    ax3.plot(time_points, response_time, '^-', color='#2ecc71', linewidth=2, markersize=6)
    ax3.set_title('Response Time Over Time', fontsize=12, fontweight='bold')
    ax3.set_xlabel('Time (hours)')
    ax3.set_ylabel('Response Time (seconds)')
    ax3.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(plots_dir / 'performance_metrics.png', dpi=150, bbox_inches='tight')
    plt.close()
    
    # 4. Feature Importance
    print("   Creating Feature Importance...")
    features = ['Packet Size', 'Flow Duration', 'Source Port', 'Destination Port', 'Protocol', 'TCP Flags']
    importance = [0.25, 0.20, 0.15, 0.15, 0.12, 0.13]
    
    plt.figure(figsize=(10, 6))
    bars = plt.barh(features, importance, color=plt.cm.viridis(np.linspace(0, 1, len(features))))
    plt.title('Feature Importance for Attack Detection', fontsize=14, fontweight='bold')
    plt.xlabel('Importance Score')
    
    # Add value labels on bars
    for i, bar in enumerate(bars):
        width = bar.get_width()
        plt.text(width + 0.01, bar.get_y() + bar.get_height()/2, f'{width:.2f}', 
                ha='left', va='center')
    
    plt.tight_layout()
    plt.savefig(plots_dir / 'feature_importance.png', dpi=150, bbox_inches='tight')
    plt.close()
    
    # 5. Confusion Matrix
    print("   Creating Confusion Matrix...")
    cm = np.array([[850, 50], [30, 70]])
    
    plt.figure(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                xticklabels=['Normal', 'Attack'], 
                yticklabels=['Normal', 'Attack'])
    plt.title('Confusion Matrix - Attack Detection', fontsize=14, fontweight='bold')
    plt.ylabel('True Label')
    plt.xlabel('Predicted Label')
    plt.tight_layout()
    plt.savefig(plots_dir / 'confusion_matrix.png', dpi=150, bbox_inches='tight')
    plt.close()
    
    print("✅ All plots generated successfully!")
    
    # List generated plots
    plot_files = list(plots_dir.glob("*.png"))
    print(f"📊 Generated {len(plot_files)} plots:")
    for plot_file in plot_files:
        size_mb = plot_file.stat().st_size / (1024 * 1024)
        print(f"   - {plot_file.name} ({size_mb:.2f} MB)")
    
    return True

if __name__ == "__main__":
    try:
        success = generate_sample_plots()
        if success:
            print("\n🎨 Plots are ready for the website!")
            print("💡 Start the API server and check the Plots tab")
        else:
            print("\n❌ Failed to generate plots")
            sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
