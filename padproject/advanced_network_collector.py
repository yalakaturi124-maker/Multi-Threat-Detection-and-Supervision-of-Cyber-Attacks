#!/usr/bin/env python3
"""
Advanced Network Data Collector for Cybersecurity Detection System
Captures real network traffic from your laptop's network interfaces
"""

import os
import sys
import time
import json
import socket
import struct
import threading
import queue
import psutil
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
import logging

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

try:
    import scapy.all as scapy
    from scapy.layers.inet import IP, TCP, UDP, ICMP
    from scapy.layers.l2 import Ether, ARP
    SCAPY_AVAILABLE = True
except ImportError:
    SCAPY_AVAILABLE = False
    print("⚠️ Scapy not available. Install with: pip install scapy")

try:
    import pyshark
    PYSHARK_AVAILABLE = True
except ImportError:
    PYSHARK_AVAILABLE = False
    print("⚠️ PyShark not available. Install with: pip install pyshark")

class AdvancedNetworkCollector:
    """
    Advanced network traffic collector with real-time analysis capabilities.
    """
    
    def __init__(self, config_path: str = "advanced_config.yaml"):
        """Initialize the network collector."""
        self.config = self._load_config(config_path)
        self.setup_logging()
        
        # Data structures
        self.packet_queue = queue.Queue(maxsize=10000)
        self.flow_table = {}
        self.statistics = {
            'total_packets': 0,
            'total_bytes': 0,
            'start_time': datetime.now(),
            'interfaces': {},
            'protocols': {},
            'attacks_detected': 0
        }
        
        # Network interfaces
        self.interfaces = self._get_network_interfaces()
        self.active_interface = None
        
        # Threading
        self.capture_thread = None
        self.analysis_thread = None
        self.running = False
        
        # Performance tracking
        self.performance_metrics = {
            'capture_rate': 0,
            'processing_rate': 0,
            'memory_usage': 0,
            'cpu_usage': 0
        }
        
        self.logger.info("Advanced Network Collector initialized")
    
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
            'data_collection': {
                'capture_interface': 'auto',
                'capture_duration': 60,
                'packet_limit': 10000,
                'filter_expression': 'tcp or udp or icmp'
            },
            'features': {
                'ip_features': True,
                'tcp_features': True,
                'statistical_features': True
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
                logging.FileHandler(log_dir / "network_collector.log"),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def _get_network_interfaces(self) -> Dict[str, Dict[str, Any]]:
        """Get available network interfaces from your laptop."""
        interfaces = {}
        
        try:
            # Get network interfaces using psutil
            net_if_addrs = psutil.net_if_addrs()
            net_if_stats = psutil.net_if_stats()
            
            for interface_name, addresses in net_if_addrs.items():
                if interface_name in net_if_stats:
                    stats = net_if_stats[interface_name]
                    
                    # Get IP addresses
                    ip_addresses = []
                    mac_address = None
                    
                    for addr in addresses:
                        if addr.family == socket.AF_INET:  # IPv4
                            ip_addresses.append(addr.address)
                        elif addr.family == socket.AF_LINK:  # MAC address
                            mac_address = addr.address
                    
                    if ip_addresses:  # Only include interfaces with IP addresses
                        interfaces[interface_name] = {
                            'name': interface_name,
                            'ip_addresses': ip_addresses,
                            'mac_address': mac_address,
                            'is_up': stats.isup,
                            'speed': stats.speed if stats.speed > 0 else 'Unknown',
                            'mtu': stats.mtu,
                            'duplex': 'Full' if stats.duplex == 2 else 'Half' if stats.duplex == 1 else 'Unknown'
                        }
            
            self.logger.info(f"Found {len(interfaces)} network interfaces")
            for name, info in interfaces.items():
                self.logger.info(f"  {name}: {info['ip_addresses'][0] if info['ip_addresses'] else 'No IP'}")
                
        except Exception as e:
            self.logger.error(f"Error getting network interfaces: {e}")
            # Fallback to basic interface detection
            interfaces = {
                'default': {
                    'name': 'default',
                    'ip_addresses': ['127.0.0.1'],
                    'mac_address': '00:00:00:00:00:00',
                    'is_up': True,
                    'speed': 'Unknown',
                    'mtu': 1500,
                    'duplex': 'Unknown'
                }
            }
        
        return interfaces
    
    def select_interface(self, interface_name: str = None) -> bool:
        """Select a network interface for capture."""
        if interface_name and interface_name in self.interfaces:
            self.active_interface = interface_name
            self.logger.info(f"Selected interface: {interface_name}")
            return True
        elif 'auto' in self.config['data_collection']['capture_interface']:
            # Auto-select the first available interface
            for name, info in self.interfaces.items():
                if info['is_up'] and info['ip_addresses']:
                    self.active_interface = name
                    self.logger.info(f"Auto-selected interface: {name}")
                    return True
        
        self.logger.error("No suitable interface found")
        return False
    
    def start_capture(self, duration: int = None) -> bool:
        """Start network traffic capture."""
        if not self.active_interface:
            if not self.select_interface():
                return False
        
        if self.running:
            self.logger.warning("Capture already running")
            return True
        
        self.running = True
        capture_duration = duration or self.config['data_collection']['capture_duration']
        
        self.logger.info(f"Starting capture on interface: {self.active_interface}")
        self.logger.info(f"Capture duration: {capture_duration} seconds")
        
        # Start capture thread
        self.capture_thread = threading.Thread(
            target=self._capture_packets,
            args=(capture_duration,),
            daemon=True
        )
        self.capture_thread.start()
        
        # Start analysis thread
        self.analysis_thread = threading.Thread(
            target=self._analyze_packets,
            daemon=True
        )
        self.analysis_thread.start()
        
        return True
    
    def stop_capture(self):
        """Stop network traffic capture."""
        self.running = False
        self.logger.info("Stopping capture...")
        
        if self.capture_thread:
            self.capture_thread.join(timeout=5)
        if self.analysis_thread:
            self.analysis_thread.join(timeout=5)
        
        self.logger.info("Capture stopped")
    
    def _capture_packets(self, duration: int):
        """Capture network packets from the selected interface."""
        start_time = time.time()
        packet_count = 0
        
        try:
            if SCAPY_AVAILABLE:
                self._capture_with_scapy(duration, start_time, packet_count)
            elif PYSHARK_AVAILABLE:
                self._capture_with_pyshark(duration, start_time, packet_count)
            else:
                self._capture_with_socket(duration, start_time, packet_count)
                
        except Exception as e:
            self.logger.error(f"Error during packet capture: {e}")
        finally:
            self.running = False
    
    def _capture_with_scapy(self, duration: int, start_time: float, packet_count: int):
        """Capture packets using Scapy."""
        interface = self.active_interface
        filter_expr = self.config['data_collection']['filter_expression']
        
        def packet_handler(packet):
            nonlocal packet_count
            if not self.running:
                return
            
            try:
                packet_data = self._extract_packet_features(packet)
                if packet_data:
                    self.packet_queue.put(packet_data, timeout=1)
                    packet_count += 1
                    
                    # Update statistics
                    self.statistics['total_packets'] += 1
                    if hasattr(packet, 'len'):
                        self.statistics['total_bytes'] += packet.len
                    
                    # Update protocol statistics
                    if hasattr(packet, 'proto'):
                        proto = str(packet.proto)
                        self.statistics['protocols'][proto] = self.statistics['protocols'].get(proto, 0) + 1
                    
            except Exception as e:
                self.logger.debug(f"Error processing packet: {e}")
        
        # Start sniffing
        scapy.sniff(
            iface=interface,
            prn=packet_handler,
            filter=filter_expr,
            store=False,
            timeout=duration
        )
    
    def _capture_with_pyshark(self, duration: int, start_time: float, packet_count: int):
        """Capture packets using PyShark."""
        interface = self.active_interface
        filter_expr = self.config['data_collection']['filter_expression']
        
        try:
            capture = pyshark.LiveCapture(
                interface=interface,
                bpf_filter=filter_expr
            )
            
            for packet in capture.sniff_continuously():
                if not self.running:
                    break
                
                if time.time() - start_time > duration:
                    break
                
                try:
                    packet_data = self._extract_pyshark_features(packet)
                    if packet_data:
                        self.packet_queue.put(packet_data, timeout=1)
                        packet_count += 1
                        
                        # Update statistics
                        self.statistics['total_packets'] += 1
                        if hasattr(packet, 'length'):
                            self.statistics['total_bytes'] += int(packet.length)
                        
                except Exception as e:
                    self.logger.debug(f"Error processing PyShark packet: {e}")
                    
        except Exception as e:
            self.logger.error(f"PyShark capture error: {e}")
    
    def _capture_with_socket(self, duration: int, start_time: float, packet_count: int):
        """Fallback capture using raw sockets."""
        try:
            # Create raw socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_IP)
            sock.bind(('', 0))
            sock.setsockopt(socket.IPPROTO_IP, socket.IP_HDRINCL, 1)
            
            sock.settimeout(1)
            
            while self.running and (time.time() - start_time) < duration:
                try:
                    data, addr = sock.recvfrom(65535)
                    if data:
                        packet_data = self._extract_raw_packet_features(data, addr)
                        if packet_data:
                            self.packet_queue.put(packet_data, timeout=1)
                            packet_count += 1
                            
                            # Update statistics
                            self.statistics['total_packets'] += 1
                            self.statistics['total_bytes'] += len(data)
                            
                except socket.timeout:
                    continue
                except Exception as e:
                    self.logger.debug(f"Socket error: {e}")
                    
        except Exception as e:
            self.logger.error(f"Socket capture error: {e}")
    
    def _extract_packet_features(self, packet) -> Optional[Dict[str, Any]]:
        """Extract features from a Scapy packet."""
        try:
            features = {
                'timestamp': datetime.now().isoformat(),
                'length': len(packet) if hasattr(packet, '__len__') else 0,
                'protocol': 'unknown'
            }
            
            # Extract IP layer features
            if IP in packet:
                ip_layer = packet[IP]
                features.update({
                    'src_ip': ip_layer.src,
                    'dst_ip': ip_layer.dst,
                    'protocol': ip_layer.proto,
                    'ttl': ip_layer.ttl,
                    'tos': ip_layer.tos,
                    'flags': ip_layer.flags
                })
            
            # Extract TCP layer features
            if TCP in packet:
                tcp_layer = packet[TCP]
                features.update({
                    'src_port': tcp_layer.sport,
                    'dst_port': tcp_layer.dport,
                    'tcp_flags': str(tcp_layer.flags),
                    'window': tcp_layer.window,
                    'seq': tcp_layer.seq,
                    'ack': tcp_layer.ack
                })
            
            # Extract UDP layer features
            elif UDP in packet:
                udp_layer = packet[UDP]
                features.update({
                    'src_port': udp_layer.sport,
                    'dst_port': udp_layer.dport,
                    'length': udp_layer.len
                })
            
            # Extract ICMP layer features
            elif ICMP in packet:
                icmp_layer = packet[ICMP]
                features.update({
                    'icmp_type': icmp_layer.type,
                    'icmp_code': icmp_layer.code
                })
            
            # Extract Ethernet layer features
            if Ether in packet:
                ether_layer = packet[Ether]
                features.update({
                    'src_mac': ether_layer.src,
                    'dst_mac': ether_layer.dst,
                    'ether_type': ether_layer.type
                })
            
            return features
            
        except Exception as e:
            self.logger.debug(f"Error extracting packet features: {e}")
            return None
    
    def _extract_pyshark_features(self, packet) -> Optional[Dict[str, Any]]:
        """Extract features from a PyShark packet."""
        try:
            features = {
                'timestamp': datetime.now().isoformat(),
                'length': int(packet.length) if hasattr(packet, 'length') else 0,
                'protocol': 'unknown'
            }
            
            # Extract IP layer features
            if hasattr(packet, 'ip'):
                features.update({
                    'src_ip': packet.ip.src,
                    'dst_ip': packet.ip.dst,
                    'protocol': packet.ip.proto,
                    'ttl': packet.ip.ttl
                })
            
            # Extract TCP layer features
            if hasattr(packet, 'tcp'):
                features.update({
                    'src_port': int(packet.tcp.srcport),
                    'dst_port': int(packet.tcp.dstport),
                    'tcp_flags': packet.tcp.flags,
                    'window': int(packet.tcp.window_size)
                })
            
            # Extract UDP layer features
            elif hasattr(packet, 'udp'):
                features.update({
                    'src_port': int(packet.udp.srcport),
                    'dst_port': int(packet.udp.dstport)
                })
            
            # Extract Ethernet layer features
            if hasattr(packet, 'eth'):
                features.update({
                    'src_mac': packet.eth.src,
                    'dst_mac': packet.eth.dst
                })
            
            return features
            
        except Exception as e:
            self.logger.debug(f"Error extracting PyShark features: {e}")
            return None
    
    def _extract_raw_packet_features(self, data: bytes, addr: tuple) -> Optional[Dict[str, Any]]:
        """Extract features from raw packet data."""
        try:
            features = {
                'timestamp': datetime.now().isoformat(),
                'length': len(data),
                'src_ip': addr[0] if addr else 'unknown',
                'dst_ip': 'unknown',
                'protocol': 'unknown'
            }
            
            # Basic IP header parsing
            if len(data) >= 20:
                ip_header = struct.unpack('!BBHHHBBH4s4s', data[:20])
                features.update({
                    'ttl': ip_header[5],
                    'protocol': ip_header[6]
                })
            
            return features
            
        except Exception as e:
            self.logger.debug(f"Error extracting raw packet features: {e}")
            return None
    
    def _analyze_packets(self):
        """Analyze captured packets in real-time."""
        while self.running:
            try:
                # Process packets in batches
                batch = []
                while len(batch) < 100 and not self.packet_queue.empty():
                    try:
                        packet = self.packet_queue.get_nowait()
                        batch.append(packet)
                    except queue.Empty:
                        break
                
                if batch:
                    self._process_packet_batch(batch)
                
                # Update performance metrics
                self._update_performance_metrics()
                
                # Small delay to prevent CPU spinning
                time.sleep(0.1)
                
            except Exception as e:
                self.logger.error(f"Error in packet analysis: {e}")
                time.sleep(1)
    
    def _process_packet_batch(self, batch: List[Dict[str, Any]]):
        """Process a batch of packets."""
        try:
            # Convert to DataFrame for analysis
            df = pd.DataFrame(batch)
            
            # Basic flow analysis
            if 'src_ip' in df.columns and 'dst_ip' in df.columns:
                flows = df.groupby(['src_ip', 'dst_ip']).agg({
                    'length': ['count', 'sum', 'mean'],
                    'timestamp': 'count'
                }).reset_index()
                
                # Update flow table
                for _, flow in flows.iterrows():
                    flow_key = f"{flow[('src_ip', '')]}_{flow[('dst_ip', '')]}"
                    self.flow_table[flow_key] = {
                        'src_ip': flow[('src_ip', '')],
                        'dst_ip': flow[('dst_ip', '')],
                        'packet_count': flow[('length', 'count')],
                        'total_bytes': flow[('length', 'sum')],
                        'avg_packet_size': flow[('length', 'mean')],
                        'last_seen': datetime.now()
                    }
            
            # Update statistics
            self.statistics['total_packets'] += len(batch)
            if 'length' in df.columns:
                self.statistics['total_bytes'] += df['length'].sum()
            
        except Exception as e:
            self.logger.error(f"Error processing packet batch: {e}")
    
    def _update_performance_metrics(self):
        """Update performance metrics."""
        try:
            # CPU and memory usage
            self.performance_metrics['cpu_usage'] = psutil.cpu_percent(interval=1)
            self.performance_metrics['memory_usage'] = psutil.virtual_memory().percent
            
            # Capture and processing rates
            current_time = time.time()
            elapsed = current_time - self.statistics['start_time'].timestamp()
            
            if elapsed > 0:
                self.performance_metrics['capture_rate'] = self.statistics['total_packets'] / elapsed
                self.performance_metrics['processing_rate'] = self.statistics['total_packets'] / elapsed
            
        except Exception as e:
            self.logger.debug(f"Error updating performance metrics: {e}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get current statistics."""
        stats = self.statistics.copy()
        stats['elapsed_time'] = (datetime.now() - stats['start_time']).total_seconds()
        stats['performance_metrics'] = self.performance_metrics.copy()
        stats['active_interface'] = self.active_interface
        stats['flow_count'] = len(self.flow_table)
        stats['queue_size'] = self.packet_queue.qsize()
        return stats
    
    def get_flow_data(self) -> List[Dict[str, Any]]:
        """Get current flow data."""
        return list(self.flow_table.values())
    
    def get_packet_sample(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get a sample of recent packets."""
        packets = []
        temp_queue = queue.Queue()
        
        # Move packets to temporary queue
        while not self.packet_queue.empty() and len(packets) < limit:
            try:
                packet = self.packet_queue.get_nowait()
                packets.append(packet)
                temp_queue.put(packet)
            except queue.Empty:
                break
        
        # Move packets back
        while not temp_queue.empty():
            self.packet_queue.put(temp_queue.get())
        
        return packets
    
    def export_data(self, format: str = 'json', filepath: str = None) -> str:
        """Export collected data."""
        if not filepath:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filepath = f"data/network_data_{timestamp}.{format}"
        
        # Ensure directory exists
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        
        try:
            if format.lower() == 'json':
                data = {
                    'statistics': self.get_statistics(),
                    'flows': self.get_flow_data(),
                    'packets': self.get_packet_sample(1000)
                }
                
                with open(filepath, 'w') as f:
                    json.dump(data, f, indent=2, default=str)
                    
            elif format.lower() == 'csv':
                # Export flows to CSV
                flows_df = pd.DataFrame(self.get_flow_data())
                flows_df.to_csv(filepath, index=False)
                
            else:
                raise ValueError(f"Unsupported format: {format}")
            
            self.logger.info(f"Data exported to: {filepath}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"Error exporting data: {e}")
            raise

def main():
    """Main function for testing the network collector."""
    print("🚀 Advanced Network Data Collector")
    print("=" * 50)
    
    # Initialize collector
    collector = AdvancedNetworkCollector()
    
    # Show available interfaces
    print("\n📡 Available Network Interfaces:")
    for name, info in collector.interfaces.items():
        status = "✅ UP" if info['is_up'] else "❌ DOWN"
        ip = info['ip_addresses'][0] if info['ip_addresses'] else 'No IP'
        print(f"  {name}: {ip} ({status})")
    
    # Select interface
    if collector.select_interface():
        print(f"\n🎯 Selected interface: {collector.active_interface}")
        
        # Start capture
        print("\n🔍 Starting network capture (30 seconds)...")
        if collector.start_capture(duration=30):
            try:
                # Monitor capture
                start_time = time.time()
                while collector.running:
                    time.sleep(2)
                    stats = collector.get_statistics()
                    elapsed = time.time() - start_time
                    
                    print(f"\r📊 Captured: {stats['total_packets']} packets, "
                          f"Flows: {stats['flow_count']}, "
                          f"Elapsed: {elapsed:.1f}s", end="")
                    
                    if elapsed >= 30:
                        break
                
                print("\n\n✅ Capture completed!")
                
                # Show results
                final_stats = collector.get_statistics()
                print(f"\n📈 Final Statistics:")
                print(f"  Total Packets: {final_stats['total_packets']:,}")
                print(f"  Total Bytes: {final_stats['total_bytes']:,}")
                print(f"  Flows Detected: {final_stats['flow_count']}")
                print(f"  Capture Rate: {final_stats['performance_metrics']['capture_rate']:.1f} pkt/s")
                
                # Export data
                print(f"\n💾 Exporting data...")
                export_path = collector.export_data('json')
                print(f"  Data exported to: {export_path}")
                
            finally:
                collector.stop_capture()
        else:
            print("❌ Failed to start capture")
    else:
        print("❌ No suitable interface found")

if __name__ == "__main__":
    main()
