import json
import sys
import os
import glob

# ANSI Colors
CYAN = "\033[1;36m"
RED = "\033[1;31m"
GREEN = "\033[1;32m"
YELLOW = "\033[1;33m"
PURPLE = "\033[1;35m"
BLUE = "\033[1;34m"
RESET = "\033[0m"

def print_header(title, color=CYAN):
    print(f"\n{color}" + "="*60)
    print(f" {title.center(58)} ")
    print("="*60 + f"{RESET}")

def draw_bar(label, value, max_val, color=RESET, width=30):
    if max_val == 0: max_val = 1
    bar_len = int((value / max_val) * width)
    bar = "█" * bar_len
    print(f"{label:<25} | {color}{bar:<30}{RESET} ({value})")

def read_hive_output(directory, transform_func=None):
    data = []
    try:
        files = glob.glob(os.path.join(directory, "*"))
        for f in files:
            if os.path.basename(f).startswith("."): continue # skip hidden
            with open(f, 'r') as file:
                for line in file:
                    parts = line.strip().split('\t')
                    if len(parts) >= 2:
                        key = parts[0]
                        val = parts[1]
                        if transform_func:
                            key, val = transform_func(key, val)
                        else:
                            val = int(val)
                        data.append((key, val))
    except Exception:
        pass
    return data

def main():
    print("\n")
    print(f"{RED}██████╗ ██████╗  █████╗ {RESET}")
    print(f"{RED}██╔══██╗██╔══██╗██╔══██╗{RESET}  COMBAT INFORMATION CENTER")
    print(f"{RED}██████╔╝██║  ██║███████║{RESET}  THREAT INTELLIGENCE DASHBOARD")
    print(f"{RED}██╔══██╗██║  ██║██╔══██║{RESET}")
    print(f"{RED}██████╔╝██████╔╝██║  ██║{RESET}")
    print(f"{RED}╚═════╝ ╚═════╝ ╚═╝  ╚═╝{RESET}")

    # 1. MapReduce Summary (Top Attackers)
    try:
        json_path = os.path.join("public", "analysis_results.json")
        with open(json_path, 'r') as f:
            jdata = json.load(f)
            
        print_header("LIVE THREAT DETECTIONS (MapReduce)", RED)
        
        # Merge brute force and scan for a unified view
        attacks = []
        for x in jdata.get("brute_force_ips", []):
            attacks.append((x["ip"], x["failed_attempts"], "BruteForce"))
        for x in jdata.get("port_scan_ips", []):
            attacks.append((x["ip"], x["scan_attempts"], "PortScan"))
        for x in jdata.get("ddos_ips", []):
            attacks.append((x["ip"], x["request_count"], "DDoS"))
        for x in jdata.get("malware_ips", []):
            attacks.append((x["ip"], x["attempt_count"], "Malware"))
            
        attacks.sort(key=lambda x: x[1], reverse=True)
        
        if not attacks:
            print("No active threats detected in this batch.")
        else:
            print(f"{'IP ADDRESS':<20} | {'TYPE':<12} | {'INTENSITY'}")
            print("-" * 60)
            for ip, count, type_ in attacks[:5]:
                color = RED if type_ in ["BruteForce", "DDoS"] else (PURPLE if type_ == "Malware" else YELLOW)
                print(f"{ip:<20} | {color}{type_:<12}{RESET} | {count}")

    except Exception as e:
        print(f"Waiting for MapReduce data... ({e})")

    # 2. Hive: User Agents (Spy vs Spy)
    ua_data = read_hive_output("hadoop/hive_ua_stats")
    if ua_data:
        print_header("ADVERSARY TOOLS (User Agents)", PURPLE)
        # Simplify UA strings for display
        clean_ua = []
        for ua, count in ua_data:
            name = ua.split("/")[0] if "/" in ua else ua.split(" ")[0]
            if "Nmap" in ua: name = "Nmap Scanner"
            if "Mozilla" in ua: name = "Web Browser"
            clean_ua.append((name, count))
            
        # Aggregate
        agg_ua = {}
        for name, count in clean_ua:
            agg_ua[name] = agg_ua.get(name, 0) + count
        
        sorted_ua = sorted(agg_ua.items(), key=lambda x: x[1], reverse=True)[:5]
        max_val = sorted_ua[0][1] if sorted_ua else 1
        
        for name, count in sorted_ua:
            color = GREEN if name == "Web Browser" else RED
            draw_bar(name, count, max_val, color)

    # 3. Hive: Hourly Activity (Golden Hour)
    time_data = read_hive_output("hadoop/hive_time_stats")
    if time_data:
        print_header("TEMPORAL ANALYSIS (Peak Hours)", BLUE)
        # Sort by hour
        time_data.sort(key=lambda x: x[0])
        max_val = max([x[1] for x in time_data]) if time_data else 1
        for hour, count in time_data:
            draw_bar(f"{hour}:00", count, max_val, BLUE)

    # 4. Hive: Geo Location
    geo_data = read_hive_output("hadoop/hive_country_stats")
    if geo_data:
        print_header("GLOBAL THREAT MAP", YELLOW)
        geo_data.sort(key=lambda x: x[1], reverse=True)
        max_val = geo_data[0][1] if geo_data else 1
        for country, count in geo_data[:5]:
             draw_bar(country, count, max_val, YELLOW)

    # 5. Hive: Risk Scoring
    risk_data = read_hive_output("hadoop/hive_risk_score")
    if risk_data:
        print_header("THE MOST WANTED (Risk Score)", RED)
        risk_data.sort(key=lambda x: x[1], reverse=True)
        print(f"{'IP ADDRESS':<20} | {'RISK SCORE'}")
        print("-" * 40)
        for ip, score in risk_data[:5]:
            print(f"{ip:<20} | {RED}{score}{RESET}")

    # 6. SIMULATION SPECIFIC DETAILS (Requested by User)
    ddos_list = jdata.get("ddos_ips", [])
    malware_list = jdata.get("malware_ips", [])
    
    if ddos_list or malware_list:
        print("\n")
        print("\033[1;31m" + "="*60)
        print("!!!  SIMULATION ATTACK DATA DETECTED  !!!".center(60))
        print("="*60 + "\033[0m")
        
        if ddos_list:
            ddos_list.sort(key=lambda x: x["request_count"], reverse=True)
            print(f"{RED}>> DDoS ATTACK CONFIRMED{RESET}")
            print(f"   Signature: HTTP 503 Service Unavailable")
            print(f"   Total Attacking IPs: {len(ddos_list)}")
            print(f"   Top Botnet Nodes:")
            for x in ddos_list[:5]:
                 tool_name = x.get('tool', 'Unknown Device')
                 print(f"   - {x['ip']} ({x['request_count']} reqs) via {CYAN}{tool_name}{RESET}")
                 
        if malware_list:
            print(f"\n{PURPLE}>> MALWARE INJECTION DETECTED{RESET}")
            print(f"   Signature: /hidden/payload.exe")
            print(f"   Infected Hosts:")
            for x in malware_list[:5]:
                tool_name = x.get('tool', 'Unknown Script')
                print(f"   - {x['ip']} ({x['attempt_count']} attempts) via {CYAN}{tool_name}{RESET}")
        print("\n")

if __name__ == "__main__":
    main()
