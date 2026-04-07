import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import random

def generate_synthetic_cybersecurity_data(n_samples=10000, attack_ratio=0.2):
    """
    Generate synthetic cybersecurity dataset with various attack types and advanced features.
    
    Parameters:
    -----------
    n_samples : int
        Total number of samples to generate
    attack_ratio : float
        Ratio of attack samples to total samples
        
    Returns:
    --------
    pandas.DataFrame
        Generated dataset
    """
    # Set random seed for reproducibility
    np.random.seed(42)
    
    # Calculate number of normal and attack samples
    n_attacks = int(n_samples * attack_ratio)
    n_normal = n_samples - n_attacks
    
    # Generate timestamps
    base_time = datetime.now()
    timestamps = [base_time + timedelta(seconds=i) for i in range(n_samples)]
    
    # Define common ports and protocols
    common_ports = {
        'HTTP': 80,
        'HTTPS': 443,
        'SSH': 22,
        'DNS': 53,
        'SMTP': 25,
        'FTP': 21,
        'MySQL': 3306,
        'RDP': 3389
    }
    
    protocols = ['TCP', 'UDP', 'ICMP']
    
    def generate_ip():
        return f"{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}"
    
    def generate_mac():
        return ':'.join([f'{random.randint(0,255):02x}' for _ in range(6)])
    
    def generate_normal_traffic(n):
        data = {
            'timestamp': timestamps[:n],
            'src_ip': [generate_ip() for _ in range(n)],
            'dst_ip': [generate_ip() for _ in range(n)],
            'src_mac': [generate_mac() for _ in range(n)],
            'dst_mac': [generate_mac() for _ in range(n)],
            'src_port': np.random.randint(1024, 65535, n),
            'dst_port': np.random.choice(list(common_ports.values()), n),
            'protocol': np.random.choice(protocols, n),
            'packet_size': np.random.normal(1500, 500, n),
            'packet_count': np.random.poisson(5, n),
            'byte_count': np.random.normal(7500, 2500, n),
            'duration': np.random.exponential(2, n),
            'tcp_flags': np.random.choice(['SYN', 'ACK', 'FIN', 'RST', 'PSH', 'URG'], n),
            'window_size': np.random.randint(1024, 65535, n),
            'ttl': np.random.randint(32, 128, n),
            'tos': np.random.randint(0, 255, n),
            'fragment_offset': np.zeros(n),
            'attack_type': ['normal'] * n
        }
        return pd.DataFrame(data)
    
    def generate_attack_traffic(n):
        attack_types = ['DoS', 'DDoS', 'PortScan', 'Probe', 'SQL_Injection', 'XSS', 'Brute_Force']
        attack_data = {
            'timestamp': timestamps[n_normal:],
            'src_ip': [generate_ip() for _ in range(n)],
            'dst_ip': [generate_ip() for _ in range(n)],
            'src_mac': [generate_mac() for _ in range(n)],
            'dst_mac': [generate_mac() for _ in range(n)],
            'src_port': np.random.randint(1024, 65535, n),
            'dst_port': np.random.choice(list(common_ports.values()), n),
            'protocol': np.random.choice(protocols, n),
            'packet_size': np.random.normal(2000, 1000, n),
            'packet_count': np.random.poisson(20, n),
            'byte_count': np.random.normal(15000, 5000, n),
            'duration': np.random.exponential(5, n),
            'tcp_flags': np.random.choice(['SYN', 'ACK', 'FIN', 'RST', 'PSH', 'URG'], n),
            'window_size': np.random.randint(1024, 65535, n),
            'ttl': np.random.randint(32, 128, n),
            'tos': np.random.randint(0, 255, n),
            'fragment_offset': np.zeros(n),
            'attack_type': np.random.choice(attack_types, n)
        }
        return pd.DataFrame(attack_data)
    
    # Generate normal and attack traffic
    df_normal = generate_normal_traffic(n_normal)
    df_attack = generate_attack_traffic(n_attacks)
    
    # Combine the data
    df = pd.concat([df_normal, df_attack], ignore_index=True)
    
    # Add attack-specific patterns
    # DoS attacks: High packet count, short duration, multiple SYN flags
    dos_mask = df['attack_type'] == 'DoS'
    df.loc[dos_mask, 'packet_count'] = np.random.poisson(50, dos_mask.sum())
    df.loc[dos_mask, 'duration'] = np.random.exponential(1, dos_mask.sum())
    df.loc[dos_mask, 'tcp_flags'] = 'SYN'
    
    # DDoS attacks: Multiple sources, high byte count, distributed pattern
    ddos_mask = df['attack_type'] == 'DDoS'
    df.loc[ddos_mask, 'src_ip'] = [generate_ip() for _ in range(ddos_mask.sum())]
    df.loc[ddos_mask, 'byte_count'] = np.random.normal(30000, 10000, ddos_mask.sum())
    df.loc[ddos_mask, 'packet_count'] = np.random.poisson(100, ddos_mask.sum())
    
    # PortScan attacks: Sequential ports, high packet count
    portscan_mask = df['attack_type'] == 'PortScan'
    df.loc[portscan_mask, 'dst_port'] = np.random.randint(1, 1024, portscan_mask.sum())
    df.loc[portscan_mask, 'packet_count'] = np.random.poisson(30, portscan_mask.sum())
    df.loc[portscan_mask, 'tcp_flags'] = 'SYN'
    
    # Probe attacks: Small packets, high frequency, unusual TTL
    probe_mask = df['attack_type'] == 'Probe'
    df.loc[probe_mask, 'packet_size'] = np.random.normal(100, 50, probe_mask.sum())
    df.loc[probe_mask, 'packet_count'] = np.random.poisson(40, probe_mask.sum())
    df.loc[probe_mask, 'ttl'] = np.random.randint(1, 32, probe_mask.sum())
    
    # SQL Injection attacks: Unusual packet patterns, specific ports
    sql_mask = df['attack_type'] == 'SQL_Injection'
    df.loc[sql_mask, 'dst_port'] = common_ports['MySQL']
    df.loc[sql_mask, 'packet_size'] = np.random.normal(2500, 1000, sql_mask.sum())
    df.loc[sql_mask, 'tcp_flags'] = 'PSH'
    
    # XSS attacks: HTTP/HTTPS ports, unusual patterns
    xss_mask = df['attack_type'] == 'XSS'
    df.loc[xss_mask, 'dst_port'] = np.random.choice([common_ports['HTTP'], common_ports['HTTPS']], xss_mask.sum())
    df.loc[xss_mask, 'packet_size'] = np.random.normal(1800, 800, xss_mask.sum())
    
    # Brute Force attacks: Multiple attempts, specific ports
    brute_mask = df['attack_type'] == 'Brute_Force'
    df.loc[brute_mask, 'dst_port'] = np.random.choice([common_ports['SSH'], common_ports['RDP']], brute_mask.sum())
    df.loc[brute_mask, 'packet_count'] = np.random.poisson(25, brute_mask.sum())
    df.loc[brute_mask, 'tcp_flags'] = 'PSH'
    
    # Ensure no zero or negative values in key features
    df['packet_count'] = df['packet_count'].clip(lower=1)
    df['duration'] = df['duration'].clip(lower=0.1)
    df['byte_count'] = df['byte_count'].clip(lower=1)
    
    # Add derived features safely
    df['bytes_per_packet'] = df['byte_count'] / df['packet_count']
    df['packets_per_second'] = df['packet_count'] / df['duration']
    df['bytes_per_second'] = df['byte_count'] / df['duration']
    
    # Clip derived features to prevent extreme values
    df['bytes_per_packet'] = df['bytes_per_packet'].clip(upper=10000)
    df['packets_per_second'] = df['packets_per_second'].clip(upper=1000)
    df['bytes_per_second'] = df['bytes_per_second'].clip(upper=100000)
    
    # Shuffle the data
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    return df

def save_dataset(df, filepath='data/cybersecurity_data.csv'):
    """
    Save the generated dataset to a CSV file.
    
    Parameters:
    -----------
    df : pandas.DataFrame
        Dataset to save
    filepath : str
        Path to save the dataset
    """
    df.to_csv(filepath, index=False)
    print(f"Dataset saved to {filepath}")
    print(f"Total samples: {len(df)}")
    print(f"Attack samples: {len(df[df['attack_type'] != 'normal'])}")
    print("\nAttack type distribution:")
    print(df['attack_type'].value_counts())
    print("\nFeature statistics:")
    print(df.describe()) 