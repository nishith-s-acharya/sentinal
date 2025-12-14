import json
import os
import glob
import csv

def read_hive_output(directory, value_type=int):
    """Reads Hive output (part files) and returns a list of dictionaries."""
    data = []
    try:
        if not os.path.exists(directory):
            print(f"Warning: Directory not found: {directory}")
            return []
            
        files = glob.glob(os.path.join(directory, "*"))
        for f in files:
            if os.path.basename(f).startswith("."): continue
            
            with open(f, 'r') as file:
                for line in file:
                    parts = line.strip().split('\t')
                    if len(parts) >= 2:
                        key = parts[0]
                        try:
                            val = value_type(parts[1])
                        except ValueError:
                            val = parts[1] # Keep as string if conversion fails
                        
                        data.append({"key": key, "value": val})
    except Exception as e:
        print(f"Error reading {directory}: {e}")
    return data

def load_country_map(csv_path):
    mapping = {}
    try:
        with open(csv_path, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['prefix'] and row['country']:
                    mapping[row['prefix'].strip()] = row['country'].strip()
    except Exception as e:
        print(f"Error loading country map: {e}")
    return mapping

def compute_country_stats(ips_directory, country_map):
    stats = {}
    try:
        if not os.path.exists(ips_directory):
            return []
            
        files = glob.glob(os.path.join(ips_directory, "*"))
        for f in files:
            if os.path.basename(f).startswith("."): continue
            
            with open(f, 'r') as file:
                for line in file:
                    ip = line.strip()
                    if not ip: continue
                    
                    # Extract prefix (first octet)
                    prefix = ip.split('.')[0]
                    country = country_map.get(prefix, 'Unknown')
                    stats[country] = stats.get(country, 0) + 1
                    
    except Exception as e:
        print(f"Error computing country stats: {e}")
        
    # Format for JSON: list of {key, value}
    result = [{"key": k, "value": v} for k, v in stats.items()]
    # Sort by count desc
    result.sort(key=lambda x: x["value"], reverse=True)
    return result[:10]

def compute_country_stats_from_logs(log_file, country_map):
    stats = {}
    try:
        if not os.path.exists(log_file):
            print(f"Warning: Log file not found: {log_file}")
            return []
            
        with open(log_file, 'r') as file:
            for line in file:
                line = line.strip()
                if not line: continue
                # Access log format: IP - - ...
                parts = line.split(' ')
                if len(parts) > 0:
                    ip = parts[0]
                    prefix = ip.split('.')[0]
                    country = country_map.get(prefix, 'Unknown')
                    stats[country] = stats.get(country, 0) + 1
                    
    except Exception as e:
        print(f"Error parse logs for country stats: {e}")
        
    result = [{"key": k, "value": v} for k, v in stats.items()]
    result.sort(key=lambda x: x["value"], reverse=True)
    return result[:10]

def main():
    print("Exporting Hive results to public/hive_results.json...")
    
    country_map = load_country_map("hadoop/ip_country_map.csv")
    
    # Compute stats directly from logs (bypass Hive issues)
    country_stats = compute_country_stats_from_logs("hadoop/access_logs.txt", country_map)
    
    results = {
        "country_stats": country_stats,
        "time_stats": read_hive_output("hadoop/hive_time_stats"),
        "ua_stats": read_hive_output("hadoop/hive_ua_stats"),
        "risk_scores": read_hive_output("hadoop/hive_risk_score")
    }

    output_path = os.path.join("public", "hive_results.json")
    try:
        with open(output_path, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"Successfully exported data to {output_path}")
    except Exception as e:
        print(f"Failed to write JSON output: {e}")

if __name__ == "__main__":
    main()
