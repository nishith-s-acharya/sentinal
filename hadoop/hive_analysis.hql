-- Analysis using default database
set hive.execution.engine=mr;

-- 1. General Threat Classification output (optional, useful for debugging)
INSERT OVERWRITE LOCAL DIRECTORY 'hadoop/hive_output'
ROW FORMAT DELIMITED
FIELDS TERMINATED BY ','
SELECT 
  ip, 
  `timestamp`, 
  method,
  path,
  protocol,
  status, 
  CASE 
    WHEN status = 401 THEN 'Failed_Login'
    WHEN status = 404 THEN 'Port_Scan'
    ELSE 'Other'
  END as threat_type
FROM threat_logs
WHERE status IN (401, 404)
LIMIT 100;

-- 2. User Agent Statistics (Adversary Tools)
INSERT OVERWRITE LOCAL DIRECTORY 'hadoop/hive_ua_stats'
ROW FORMAT DELIMITED FIELDS TERMINATED BY '\t'
SELECT user_agent, COUNT(*)
FROM threat_logs
GROUP BY user_agent;

-- 3. Temporal Analysis (Peak Hours)
-- Extract hour from [12/Dec/2025:10:00:00 +0000]
INSERT OVERWRITE LOCAL DIRECTORY 'hadoop/hive_time_stats'
ROW FORMAT DELIMITED FIELDS TERMINATED BY '\t'
SELECT substr(`timestamp`, 13, 2), COUNT(*)
FROM threat_logs
GROUP BY substr(`timestamp`, 13, 2);

-- 4. Risk Scoring (The Most Wanted)
-- Assign points: 401=10, 404=5, 503=20 (DDoS), Malware=50
INSERT OVERWRITE LOCAL DIRECTORY 'hadoop/hive_risk_score'
ROW FORMAT DELIMITED FIELDS TERMINATED BY '\t'
SELECT ip, 
  SUM(CASE 
    WHEN status = 401 THEN 10 
    WHEN status = 404 THEN 5 
    WHEN status = 503 THEN 20
    WHEN message LIKE '%payload.exe%' THEN 50
    ELSE 1 
  END) as score
FROM threat_logs
GROUP BY ip
ORDER BY score DESC
LIMIT 20;
