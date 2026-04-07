#!/usr/bin/env python3
"""
Advanced Visualization Engine for Cybersecurity Detection System
Real-time charts, graphs, and interactive visualizations
"""

import os
import sys
import time
import json
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
import logging
import threading
import queue

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

try:
    import matplotlib.pyplot as plt
    import matplotlib.animation as animation
    from matplotlib.patches import Rectangle
    import seaborn as sns
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    print("⚠️ Matplotlib not available. Install with: pip install matplotlib")

try:
    import plotly.graph_objects as go
    import plotly.express as px
    from plotly.subplots import make_subplots
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False
    print("⚠️ Plotly not available. Install with: pip install plotly")

class AdvancedVisualizationEngine:
    """
    Advanced visualization engine for real-time cybersecurity data.
    """
    
    def __init__(self, config_path: str = "advanced_config.yaml"):
        """Initialize the visualization engine."""
        self.config = self._load_config(config_path)
        self.setup_logging()
        
        # Data storage
        self.data_queue = queue.Queue(maxsize=10000)
        self.chart_data = {}
        self.performance_history = []
        
        # Chart objects
        self.charts = {}
        self.figures = {}
        
        # Real-time updates
        self.update_thread = None
        self.running = False
        self.update_interval = self.config['visualization']['update_interval']
        
        # Chart configuration
        self.chart_config = self.config['visualization']['chart_config']
        
        # Setup matplotlib style
        if MATPLOTLIB_AVAILABLE:
            self._setup_matplotlib()
        
        self.logger.info("Advanced Visualization Engine initialized")
    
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
            'visualization': {
                'update_interval': 1.0,
                'chart_config': {
                    'figure_size': [12, 8],
                    'dpi': 100,
                    'theme': 'dark_background'
                }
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
                logging.FileHandler(log_dir / "visualization.log"),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def _setup_matplotlib(self):
        """Setup matplotlib configuration."""
        try:
            # Set style
            plt.style.use(self.chart_config.get('theme', 'default'))
            
            # Configure for better performance
            plt.rcParams['figure.figsize'] = self.chart_config.get('figure_size', [12, 8])
            plt.rcParams['figure.dpi'] = self.chart_config.get('dpi', 100)
            plt.rcParams['animation.html'] = 'jshtml'
            
            # Set seaborn style
            sns.set_theme(style="darkgrid")
            
        except Exception as e:
            self.logger.error(f"Error setting up matplotlib: {e}")
    
    def add_data(self, data: Dict[str, Any], chart_type: str = 'auto'):
        """Add data to the visualization queue."""
        try:
            data_entry = {
                'data': data,
                'chart_type': chart_type,
                'timestamp': datetime.now().isoformat()
            }
            
            self.data_queue.put(data_entry, timeout=1)
            
        except queue.Full:
            self.logger.warning("Data queue full, dropping oldest data")
            try:
                self.data_queue.get_nowait()  # Remove oldest
                self.data_queue.put(data_entry, timeout=1)
            except:
                pass
    
    def start_real_time_updates(self):
        """Start real-time chart updates."""
        if self.running:
            self.logger.warning("Real-time updates already running")
            return
        
        self.running = True
        self.update_thread = threading.Thread(target=self._update_loop, daemon=True)
        self.update_thread.start()
        
        self.logger.info("Real-time visualization updates started")
    
    def stop_real_time_updates(self):
        """Stop real-time chart updates."""
        self.running = False
        if self.update_thread:
            self.update_thread.join(timeout=5)
        
        self.logger.info("Real-time visualization updates stopped")
    
    def _update_loop(self):
        """Main update loop for real-time charts."""
        while self.running:
            try:
                # Process data queue
                self._process_data_queue()
                
                # Update charts
                self._update_charts()
                
                # Sleep for update interval
                time.sleep(self.update_interval)
                
            except Exception as e:
                self.logger.error(f"Error in update loop: {e}")
                time.sleep(1)
    
    def _process_data_queue(self):
        """Process data from the queue."""
        while not self.data_queue.empty():
            try:
                data_entry = self.data_queue.get_nowait()
                self._process_data_entry(data_entry)
            except queue.Empty:
                break
            except Exception as e:
                self.logger.error(f"Error processing data entry: {e}")
    
    def _process_data_entry(self, data_entry: Dict[str, Any]):
        """Process a single data entry."""
        try:
            data = data_entry['data']
            chart_type = data_entry['chart_type']
            timestamp = data_entry['timestamp']
            
            # Determine chart type if auto
            if chart_type == 'auto':
                chart_type = self._auto_detect_chart_type(data)
            
            # Store data for charts
            if chart_type not in self.chart_data:
                self.chart_data[chart_type] = []
            
            self.chart_data[chart_type].append({
                'data': data,
                'timestamp': timestamp
            })
            
            # Keep only recent data (last 1000 entries)
            if len(self.chart_data[chart_type]) > 1000:
                self.chart_data[chart_type] = self.chart_data[chart_type][-1000:]
            
        except Exception as e:
            self.logger.error(f"Error processing data entry: {e}")
    
    def _auto_detect_chart_type(self, data: Dict[str, Any]) -> str:
        """Auto-detect the appropriate chart type for the data."""
        try:
            # Check for network traffic data
            if 'src_ip' in data and 'dst_ip' in data:
                return 'network_traffic_flow'
            
            # Check for attack data
            if 'attack_type' in data or 'threat_level' in data:
                return 'attack_distribution'
            
            # Check for performance data
            if 'cpu_usage' in data or 'memory_usage' in data:
                return 'system_metrics'
            
            # Check for model performance data
            if 'accuracy' in data or 'f1_score' in data:
                return 'model_performance'
            
            # Default to general data
            return 'general_data'
            
        except Exception as e:
            self.logger.debug(f"Error auto-detecting chart type: {e}")
            return 'general_data'
    
    def _update_charts(self):
        """Update all active charts."""
        try:
            for chart_type, data_list in self.chart_data.items():
                if data_list:
                    self._update_chart(chart_type, data_list)
        except Exception as e:
            self.logger.error(f"Error updating charts: {e}")
    
    def _update_chart(self, chart_type: str, data_list: List[Dict[str, Any]]):
        """Update a specific chart type."""
        try:
            if chart_type == 'network_traffic_flow':
                self._update_network_traffic_chart(data_list)
            elif chart_type == 'attack_distribution':
                self._update_attack_distribution_chart(data_list)
            elif chart_type == 'system_metrics':
                self._update_system_metrics_chart(data_list)
            elif chart_type == 'model_performance':
                self._update_model_performance_chart(data_list)
            else:
                self._update_general_chart(chart_type, data_list)
                
        except Exception as e:
            self.logger.error(f"Error updating {chart_type} chart: {e}")
    
    def _update_network_traffic_chart(self, data_list: List[Dict[str, Any]]):
        """Update network traffic flow chart."""
        try:
            if not MATPLOTLIB_AVAILABLE:
                return
            
            # Extract data
            timestamps = [pd.to_datetime(d['timestamp']) for d in data_list]
            src_ips = [d['data'].get('src_ip', 'unknown') for d in data_list]
            dst_ips = [d['data'].get('dst_ip', 'unknown') for d in data_list]
            protocols = [d['data'].get('protocol', 'unknown') for d in data_list]
            
            # Create figure if not exists
            if 'network_traffic' not in self.figures:
                fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(15, 10))
                self.figures['network_traffic'] = fig
                self.charts['network_traffic'] = {'ax1': ax1, 'ax2': ax2}
            
            ax1, ax2 = self.charts['network_traffic']['ax1'], self.charts['network_traffic']['ax2']
            
            # Clear previous plots
            ax1.clear()
            ax2.clear()
            
            # Plot 1: Protocol distribution over time
            protocol_counts = pd.Series(protocols).value_counts()
            ax1.bar(protocol_counts.index, protocol_counts.values, color='skyblue')
            ax1.set_title('Network Protocol Distribution', fontsize=14, fontweight='bold')
            ax1.set_ylabel('Packet Count')
            ax1.tick_params(axis='x', rotation=45)
            
            # Plot 2: Traffic flow over time
            df = pd.DataFrame({
                'timestamp': timestamps,
                'src_ip': src_ips,
                'dst_ip': dst_ips
            })
            
            # Group by time windows
            df['time_window'] = df['timestamp'].dt.floor('1min')
            flow_counts = df.groupby('time_window').size()
            
            ax2.plot(flow_counts.index, flow_counts.values, 'o-', color='red', linewidth=2)
            ax2.set_title('Network Traffic Flow Over Time', fontsize=14, fontweight='bold')
            ax2.set_xlabel('Time')
            ax2.set_ylabel('Flow Count')
            ax2.tick_params(axis='x', rotation=45)
            ax2.grid(True, alpha=0.3)
            
            plt.tight_layout()
            
        except Exception as e:
            self.logger.error(f"Error updating network traffic chart: {e}")
    
    def _update_attack_distribution_chart(self, data_list: List[Dict[str, Any]]):
        """Update attack distribution chart."""
        try:
            if not MATPLOTLIB_AVAILABLE:
                return
            
            # Extract attack data
            attack_types = []
            threat_levels = []
            
            for data_entry in data_list:
                data = data_entry['data']
                if 'attack_type' in data:
                    attack_types.append(data['attack_type'])
                if 'threat_level' in data:
                    threat_levels.append(data['threat_level'])
            
            if not attack_types and not threat_levels:
                return
            
            # Create figure if not exists
            if 'attack_distribution' not in self.figures:
                fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
                self.figures['attack_distribution'] = fig
                self.charts['attack_distribution'] = {'ax1': ax1, 'ax2': ax2}
            
            ax1, ax2 = self.charts['attack_distribution']['ax1'], self.charts['attack_distribution']['ax2']
            
            # Clear previous plots
            ax1.clear()
            ax2.clear()
            
            # Plot 1: Attack type distribution
            if attack_types:
                attack_counts = pd.Series(attack_types).value_counts()
                colors = plt.cm.Set3(np.linspace(0, 1, len(attack_counts)))
                ax1.pie(attack_counts.values, labels=attack_counts.index, autopct='%1.1f%%', 
                       colors=colors, startangle=90)
                ax1.set_title('Attack Type Distribution', fontsize=14, fontweight='bold')
            
            # Plot 2: Threat level distribution
            if threat_levels:
                threat_counts = pd.Series(threat_levels).value_counts()
                bars = ax2.bar(threat_counts.index, threat_counts.values, 
                              color=['red', 'orange', 'yellow', 'green'])
                ax2.set_title('Threat Level Distribution', fontsize=14, fontweight='bold')
                ax2.set_ylabel('Count')
                
                # Color bars based on threat level
                for bar, level in zip(bars, threat_counts.index):
                    if level == 'high':
                        bar.set_color('red')
                    elif level == 'medium':
                        bar.set_color('orange')
                    elif level == 'low':
                        bar.set_color('green')
            
            plt.tight_layout()
            
        except Exception as e:
            self.logger.error(f"Error updating attack distribution chart: {e}")
    
    def _update_system_metrics_chart(self, data_list: List[Dict[str, Any]]):
        """Update system metrics chart."""
        try:
            if not MATPLOTLIB_AVAILABLE:
                return
            
            # Extract system metrics
            timestamps = []
            cpu_usage = []
            memory_usage = []
            network_usage = []
            
            for data_entry in data_list:
                data = data_entry['data']
                timestamps.append(pd.to_datetime(data_entry['timestamp']))
                cpu_usage.append(data.get('cpu_usage', 0))
                memory_usage.append(data.get('memory_usage', 0))
                network_usage.append(data.get('network_usage', 0))
            
            if not timestamps:
                return
            
            # Create figure if not exists
            if 'system_metrics' not in self.figures:
                fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(15, 12))
                self.figures['system_metrics'] = fig
                self.charts['system_metrics'] = {'ax1': ax1, 'ax2': ax2, 'ax3': ax3}
            
            ax1, ax2, ax3 = (self.charts['system_metrics']['ax1'], 
                            self.charts['system_metrics']['ax2'],
                            self.charts['system_metrics']['ax3'])
            
            # Clear previous plots
            ax1.clear()
            ax2.clear()
            ax3.clear()
            
            # Plot 1: CPU Usage
            ax1.plot(timestamps, cpu_usage, 'o-', color='red', linewidth=2, markersize=4)
            ax1.set_title('CPU Usage Over Time', fontsize=12, fontweight='bold')
            ax1.set_ylabel('CPU Usage (%)')
            ax1.set_ylim(0, 100)
            ax1.grid(True, alpha=0.3)
            
            # Plot 2: Memory Usage
            ax2.plot(timestamps, memory_usage, 's-', color='blue', linewidth=2, markersize=4)
            ax2.set_title('Memory Usage Over Time', fontsize=12, fontweight='bold')
            ax2.set_ylabel('Memory Usage (%)')
            ax2.set_ylim(0, 100)
            ax2.grid(True, alpha=0.3)
            
            # Plot 3: Network Usage
            ax3.plot(timestamps, network_usage, '^-', color='green', linewidth=2, markersize=4)
            ax3.set_title('Network Usage Over Time', fontsize=12, fontweight='bold')
            ax3.set_xlabel('Time')
            ax3.set_ylabel('Network Usage (MB/s)')
            ax3.grid(True, alpha=0.3)
            
            # Format x-axis
            for ax in [ax1, ax2, ax3]:
                ax.tick_params(axis='x', rotation=45)
            
            plt.tight_layout()
            
        except Exception as e:
            self.logger.error(f"Error updating system metrics chart: {e}")
    
    def _update_model_performance_chart(self, data_list: List[Dict[str, Any]]):
        """Update model performance chart."""
        try:
            if not MATPLOTLIB_AVAILABLE:
                return
            
            # Extract model performance data
            model_names = []
            accuracies = []
            f1_scores = []
            training_times = []
            
            for data_entry in data_list:
                data = data_entry['data']
                if 'model_name' in data:
                    model_names.append(data['model_name'])
                    accuracies.append(data.get('accuracy', 0))
                    f1_scores.append(data.get('f1_score', 0))
                    training_times.append(data.get('training_time', 0))
            
            if not model_names:
                return
            
            # Create figure if not exists
            if 'model_performance' not in self.figures:
                fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
                self.figures['model_performance'] = fig
                self.charts['model_performance'] = {'ax1': ax1, 'ax2': ax2}
            
            ax1, ax2 = self.charts['model_performance']['ax1'], self.charts['model_performance']['ax2']
            
            # Clear previous plots
            ax1.clear()
            ax2.clear()
            
            # Plot 1: Model Accuracy Comparison
            bars1 = ax1.bar(model_names, accuracies, color='skyblue', alpha=0.8)
            ax1.set_title('Model Accuracy Comparison', fontsize=14, fontweight='bold')
            ax1.set_ylabel('Accuracy Score')
            ax1.set_ylim(0, 1)
            
            # Add value labels on bars
            for bar in bars1:
                height = bar.get_height()
                ax1.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                        f'{height:.3f}', ha='center', va='bottom')
            
            # Plot 2: Training Time vs F1 Score
            scatter = ax2.scatter(training_times, f1_scores, c=accuracies, 
                                cmap='viridis', s=100, alpha=0.7)
            ax2.set_title('Training Time vs F1 Score', fontsize=14, fontweight='bold')
            ax2.set_xlabel('Training Time (seconds)')
            ax2.set_ylabel('F1 Score')
            ax2.grid(True, alpha=0.3)
            
            # Add colorbar
            cbar = plt.colorbar(scatter, ax=ax2)
            cbar.set_label('Accuracy')
            
            # Add model name labels
            for i, name in enumerate(model_names):
                ax2.annotate(name, (training_times[i], f1_scores[i]), 
                           xytext=(5, 5), textcoords='offset points')
            
            plt.tight_layout()
            
        except Exception as e:
            self.logger.error(f"Error updating model performance chart: {e}")
    
    def _update_general_chart(self, chart_type: str, data_list: List[Dict[str, Any]]):
        """Update general chart for unknown data types."""
        try:
            if not MATPLOTLIB_AVAILABLE:
                return
            
            # Create simple line chart
            if chart_type not in self.figures:
                fig, ax = plt.subplots(figsize=(12, 6))
                self.figures[chart_type] = fig
                self.charts[chart_type] = {'ax': ax}
            
            ax = self.charts[chart_type]['ax']
            ax.clear()
            
            # Extract numerical data
            timestamps = [pd.to_datetime(d['timestamp']) for d in data_list]
            
            # Find numerical columns in the first data entry
            if data_list:
                first_data = data_list[0]['data']
                numerical_cols = [k for k, v in first_data.items() 
                                if isinstance(v, (int, float)) and k != 'timestamp']
                
                if numerical_cols:
                    # Plot each numerical column
                    for col in numerical_cols[:5]:  # Limit to 5 columns
                        values = [d['data'].get(col, 0) for d in data_list]
                        ax.plot(timestamps, values, 'o-', label=col, linewidth=2, markersize=4)
                    
                    ax.set_title(f'{chart_type.replace("_", " ").title()}', fontsize=14, fontweight='bold')
                    ax.set_xlabel('Time')
                    ax.set_ylabel('Value')
                    ax.legend()
                    ax.grid(True, alpha=0.3)
                    ax.tick_params(axis='x', rotation=45)
            
            plt.tight_layout()
            
        except Exception as e:
            self.logger.error(f"Error updating general chart: {e}")
    
    def save_charts(self, directory: str = "charts") -> List[str]:
        """Save all charts as image files."""
        saved_files = []
        
        try:
            # Ensure directory exists
            Path(directory).mkdir(parents=True, exist_ok=True)
            
            # Save each chart
            for chart_name, fig in self.figures.items():
                if fig is not None:
                    filepath = os.path.join(directory, f"{chart_name}.png")
                    fig.savefig(filepath, dpi=self.chart_config.get('dpi', 100), 
                              bbox_inches='tight')
                    saved_files.append(filepath)
            
            self.logger.info(f"Saved {len(saved_files)} charts to {directory}")
            
        except Exception as e:
            self.logger.error(f"Error saving charts: {e}")
            raise
        
        return saved_files
    
    def get_chart_data(self) -> Dict[str, Any]:
        """Get current chart data for web interface."""
        chart_info = {}
        
        for chart_type, data_list in self.chart_data.items():
            if data_list:
                chart_info[chart_type] = {
                    'data_points': len(data_list),
                    'latest_timestamp': data_list[-1]['timestamp'],
                    'sample_data': data_list[-1]['data'] if data_list else {}
                }
        
        return {
            'active_charts': list(self.chart_data.keys()),
            'chart_info': chart_info,
            'total_charts': len(self.chart_data),
            'update_interval': self.update_interval,
            'running': self.running
        }
    
    def cleanup(self):
        """Cleanup resources."""
        self.stop_real_time_updates()
        
        # Close all figures
        for fig in self.figures.values():
            if fig is not None:
                plt.close(fig)

def main():
    """Main function for testing the visualization engine."""
    print("🚀 Advanced Visualization Engine Test")
    print("=" * 50)
    
    # Initialize engine
    viz_engine = AdvancedVisualizationEngine()
    
    try:
        # Start real-time updates
        viz_engine.start_real_time_updates()
        
        # Add sample data
        print("📊 Adding sample data...")
        
        # Network traffic data
        for i in range(50):
            network_data = {
                'src_ip': f'192.168.1.{np.random.randint(1, 255)}',
                'dst_ip': f'10.0.0.{np.random.randint(1, 255)}',
                'protocol': np.random.choice(['TCP', 'UDP', 'ICMP']),
                'length': np.random.randint(64, 1500)
            }
            viz_engine.add_data(network_data, 'network_traffic_flow')
            time.sleep(0.1)
        
        # Attack data
        for i in range(30):
            attack_data = {
                'attack_type': np.random.choice(['DoS', 'DDoS', 'PortScan', 'SQL_Injection']),
                'threat_level': np.random.choice(['low', 'medium', 'high']),
                'confidence': np.random.uniform(0.5, 1.0)
            }
            viz_engine.add_data(attack_data, 'attack_distribution')
            time.sleep(0.1)
        
        # System metrics
        for i in range(40):
            system_data = {
                'cpu_usage': np.random.uniform(20, 80),
                'memory_usage': np.random.uniform(40, 90),
                'network_usage': np.random.uniform(1, 100)
            }
            viz_engine.add_data(system_data, 'system_metrics')
            time.sleep(0.1)
        
        # Model performance
        for i in range(20):
            model_data = {
                'model_name': np.random.choice(['RandomForest', 'XGBoost', 'LightGBM', 'NeuralNet']),
                'accuracy': np.random.uniform(0.7, 0.95),
                'f1_score': np.random.uniform(0.6, 0.9),
                'training_time': np.random.uniform(10, 300)
            }
            viz_engine.add_data(model_data, 'model_performance')
            time.sleep(0.1)
        
        # Wait for processing
        print("⏳ Waiting for data processing...")
        time.sleep(5)
        
        # Show chart data
        chart_data = viz_engine.get_chart_data()
        print(f"\n📈 Chart Information:")
        print(f"  Active Charts: {chart_data['active_charts']}")
        print(f"  Total Charts: {chart_data['total_charts']}")
        print(f"  Running: {chart_data['running']}")
        
        # Save charts
        print(f"\n💾 Saving charts...")
        saved_files = viz_engine.save_charts()
        print(f"✅ Saved {len(saved_files)} charts")
        
        # Wait a bit more
        time.sleep(3)
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        viz_engine.cleanup()

if __name__ == "__main__":
    main()
