#!/usr/bin/env python3
import sys
import re

# Regex to parse common log format roughly
# Example: 192.168.1.1 - - [12/Dec/2025:10:00:00 +0000] "POST /login HTTP/1.1" 401 128 "Invalid credentials"
# Regex to parse common log format roughly
# Example: 192.168.1.1 - - [12/Dec/2025:10:00:00 +0000] "POST /login HTTP/1.1" 401 128 "Invalid credentials" "Mozilla/5.0..."
LOG_PATTERN = re.compile(r'(\d+\.\d+\.\d+\.\d+) - - \[(.*?)\] "(.*?)" (\d+) (\d+) "(.*?)" "(.*?)"')

def main():
    for line in sys.stdin:
        line = line.strip()
        match = LOG_PATTERN.match(line)
        if match:
            ip = match.group(1)
            timestamp = match.group(2)
            request = match.group(3)
            status = int(match.group(4))
            referrer = match.group(6)
            message = match.group(7) # User Agent is now here
            
            # Detect Failed Login
            if "POST /login" in request and status == 401:
                 print(f"{ip}_LOGIN_FAIL\t1")
                 
            # Detect DDoS (Simulated via 503 Service Unavailable)
            elif status == 503:
                # Pass 1 + User Agent name
                print(f"{ip}_DDOS_ATTACK\t1|{message}")
                
            # Detect Malware/Exploits
            elif "payload.exe" in request or "cmd.exe" in request:
                print(f"{ip}_MALWARE_ATTACK\t1|{message}")
                 
            # Detect Potential Port Scan (CONNECT or scanning distinct ports)
            elif "CONNECT" in request:
                print(f"{ip}_PORT_SCAN\t1")
                
            # General Activity
            print(f"{ip}_ACTIVITY\t1")

if __name__ == "__main__":
    main()
