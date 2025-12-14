#!/usr/bin/env python3
import sys
import json

def main():
    current_key = None
    current_count = 0
    current_ua = "Unknown"
    
    results = {
        "brute_force_ips": [],
        "port_scan_ips": [],
        "ddos_ips": [],
        "malware_ips": [],
        "total_activity": {}
    }

    # standard Hadoop streaming reducer loop
    for line in sys.stdin:
        line = line.strip()
        try:
            key, val = line.split('\t', 1)
            
            # Helper to parse Value which might be just "1" or "1|UserAgent"
            if "|" in val:
                count_str, ua = val.split("|", 1)
                count = int(count_str)
            else:
                count = int(val)
                ua = None
                
        except ValueError:
            continue

        if current_key == key:
            current_count += count
            if ua and current_ua == "Unknown":
                current_ua = ua
        else:
            if current_key:
                # Process the previous key
                process_key(current_key, current_count, current_ua, results)
            current_key = key
            current_count = count
            current_ua = ua if ua else "Unknown"

    # Process final key
    if current_key:
        process_key(current_key, current_count, current_ua, results)
        
    print(json.dumps(results, indent=2))

def process_key(key, count, ua, results):
    if "_LOGIN_FAIL" in key:
        ip = key.replace("_LOGIN_FAIL", "")
        if count >= 5: 
            results["brute_force_ips"].append({"ip": ip, "failed_attempts": count})
            
    elif "_PORT_SCAN" in key:
        ip = key.replace("_PORT_SCAN", "")
        if count >= 5:
            results["port_scan_ips"].append({"ip": ip, "scan_attempts": count})

    elif "_DDOS_ATTACK" in key:
        ip = key.replace("_DDOS_ATTACK", "")
        if count >= 5:
            results["ddos_ips"].append({"ip": ip, "request_count": count, "tool": ua})

    elif "_MALWARE_ATTACK" in key:
        ip = key.replace("_MALWARE_ATTACK", "")
        results["malware_ips"].append({"ip": ip, "attempt_count": count, "tool": ua})
            
    elif "_ACTIVITY" in key:
        ip = key.replace("_ACTIVITY", "")
        results["total_activity"][ip] = count

if __name__ == "__main__":
    main()
