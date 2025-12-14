-- Using default database for simplicity in embedded mode
-- Define external table pointing to our HDFS logs
-- Using RegexSerDe to parse the Apache Access Log format
CREATE EXTERNAL TABLE IF NOT EXISTS threat_logs (
  ip STRING,
  `timestamp` STRING,
  method STRING,
  path STRING,
  protocol STRING,
  status INT,
  size INT,
  referrer STRING,
  user_agent STRING
)
ROW FORMAT SERDE 'org.apache.hadoop.hive.serde2.RegexSerDe'
WITH SERDEPROPERTIES (
  "input.regex" = "^(\\S+) \\S+ \\S+ \\[(.*?)\\] \"(\\S+) (\\S+) (\\S+)\" (\\d+) (\\S+) \"([^\"]*)\" \"([^\"]*)\"$"
)
STORED AS TEXTFILE
LOCATION '/Users/nishiths/Developer/BDA/hdfs_data/logs';
