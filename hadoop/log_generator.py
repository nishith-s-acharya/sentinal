import random
import time
from datetime import datetime, timedelta

# Common prefixes from ip_country_map.csv for realistic distribution
COUNTRY_PREFIXES = [10, 12, 14, 18, 20, 25, 40, 41, 42, 43, 81, 87, 91, 103, 116, 120, 156, 180, 192]

def generate_ip(prefix=None):
    if prefix is None:
        # 50% chance to pick a known country, 50% random
        if random.random() < 0.5:
            prefix = random.choice(COUNTRY_PREFIXES)
        else:
            prefix = random.randint(10, 255)
            
    return f"{prefix}.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(0, 255)}"

def generate_log_entry(timestamp):
    ip = generate_ip()
    endpoints = ["/login", "/admin", "/dashboard", "/api/v1/data", "/contact"]
    status_codes = [200, 401, 403, 404, 500]
    
    # Simulate specific attack patterns
    attack_type = random.choices(["normal", "brute_force", "port_scan"], weights=[0.7, 0.2, 0.1])[0]
    
    # User Agents
    user_agents = {
        "normal": [
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36", 
            "Mozilla/5.0 (iPhone; CPU iPhone OS 17_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Mobile/15E148 Safari/604.1"
        ],
        "attacker": [
            "sqlmap/1.6.10#stable",
            "Hydra/9.1",
            "Nmap Scripting Engine",
            "Mozilla/5.0 (compatible; Nmap Scripting Engine; https://nmap.org/book/nse.html)",
            "Nikto/2.1.6"
        ]
    }

    logs = []
    
    if attack_type == "brute_force":
        target_ip = generate_ip()
        ua = random.choice(user_agents["attacker"]) # Attackers use tools
        for _ in range(random.randint(5, 20)):
            t_str = (timestamp + timedelta(seconds=random.randint(1, 10))).strftime("%d/%b/%Y:%H:%M:%S +0000")
            logs.append(f'{target_ip} - - [{t_str}] "POST /login HTTP/1.1" 401 128 "Invalid credentials" "{ua}"')
            
    elif attack_type == "port_scan":
        target_ip = generate_ip()
        ua = random.choice(user_agents["attacker"])
        ports = random.sample(range(20, 1024), k=random.randint(5, 15))
        for port in ports:
            t_str = (timestamp + timedelta(seconds=random.randint(1, 5))).strftime("%d/%b/%Y:%H:%M:%S +0000")
            logs.append(f'{target_ip} - - [{t_str}] "CONNECT {target_ip}:{port} HTTP/1.1" 404 0 "-" "{ua}"')

    else: # Normal traffic
        ua = random.choice(user_agents["normal"])
        for _ in range(random.randint(1, 5)):
             t_str = (timestamp + timedelta(seconds=random.randint(1, 60))).strftime("%d/%b/%Y:%H:%M:%S +0000")
             endpoint = random.choice(endpoints)
             status = 200 if endpoint != "/admin" else 403
             # Simulate data exfiltration (rare large size)
             size = random.randint(100, 2000)
             if random.random() < 0.02: # 2% chance of large transfer
                 size = random.randint(5000, 15000)
                 
             logs.append(f'{ip} - - [{t_str}] "GET {endpoint} HTTP/1.1" {status} {size} "-" "{ua}"')

    return logs

import json
import os
import sys

def main():
    start_time = datetime.now()
    all_logs = []
    
    # Check for Simulation Config
    config_path = "hadoop/simulation_config.json"
    sim_type = "random"
    sim_count = 1  # Multiplier
    
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
                sim_type = config.get("type", "random")
                sim_count = config.get("count", 1)
        except:
            pass
            
    # Base generation loop
    # If simulation is active, focus entirely on that attack type
    
    if sim_type != "random":
        # Targeted Attack Mode
        current_time = start_time
        target_ip = generate_ip() # Victim
        
        # Scale count: input is "Intensity" (1-20). 
        # 1 = 100 logs, 20 = 2000 logs (approx)
        total_events = sim_count * 100
        
        # Botnet Pool (Reuse IPs to trigger thresholds)
        botnet_pool = [generate_ip() for _ in range(50)] # 50 zombies
        
        for _ in range(total_events):
            t_str = (current_time + timedelta(milliseconds=random.randint(1, 1000))).strftime("%d/%b/%Y:%H:%M:%S +0000")
            
            if sim_type == "ddos":
                # Flood from many IPs to one target
                attacker = random.choice(botnet_pool)
                all_logs.append(f'{attacker} - - [{t_str}] "GET / HTTP/1.1" 503 0 "-" "Simulated-Botnet/1.0"')
                
            elif sim_type == "brute_force":
                # Force specific attack
                attacker = generate_ip(prefix=192) # Internal/Known
                all_logs.append(f'{attacker} - - [{t_str}] "POST /login HTTP/1.1" 401 128 "-" "Hydra/9.1"')
                
            elif sim_type == "port_scan":
                attacker = "10.0.0.66" # Specific attacker
                port = random.randint(1, 65535)
                all_logs.append(f'{attacker} - - [{t_str}] "CONNECT 192.168.1.1:{port} HTTP/1.1" 404 0 "-" "Nmap Scripting Engine"')
                
            elif sim_type == "malware":
                attacker = generate_ip()
                all_logs.append(f'{attacker} - - [{t_str}] "GET /hidden/payload.exe HTTP/1.1" 200 15400 "-" "Python/3.9 request"')

            current_time += timedelta(milliseconds=10)
            
    else:
        # Standard Random Generation (Original Logic)
        for i in range(60): 
            current_time = start_time + timedelta(minutes=i)
            # Add some baseline traffic even during simulation? No, replace it to be clear.
            for _ in range(random.randint(5, 20)): 
                all_logs.extend(generate_log_entry(current_time))
            
    # Output logs
    for log in all_logs:
        print(log)

if __name__ == "__main__":
    main()
