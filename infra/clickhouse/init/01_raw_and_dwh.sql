CREATE DATABASE IF NOT EXISTS raw;
CREATE DATABASE IF NOT EXISTS dwh;

CREATE TABLE IF NOT EXISTS raw.pg_orders_cdc_queue
(
  payload String
)
ENGINE = Kafka
SETTINGS
  kafka_broker_list = 'kafka:9092',
  kafka_topic_list = 'dbserver1.public.app_orders',
  kafka_group_name = 'clickhouse-orders-cdc',
  kafka_format = 'JSONAsString',
  kafka_num_consumers = 1;

CREATE TABLE IF NOT EXISTS dwh.orders_cdc
(
  event_ts DateTime DEFAULT now(),
  payload String
)
ENGINE = MergeTree
ORDER BY (event_ts);

CREATE MATERIALIZED VIEW IF NOT EXISTS raw.mv_pg_orders_to_dwh
TO dwh.orders_cdc
AS
SELECT
  now() AS event_ts,
  payload
FROM raw.pg_orders_cdc_queue;

CREATE TABLE IF NOT EXISTS raw.user_events_queue
(
  event_time DateTime,
  event_type String,
  user_id UInt64,
  source String
)
ENGINE = Kafka
SETTINGS
  kafka_broker_list = 'kafka:9092',
  kafka_topic_list = 'user_events',
  kafka_group_name = 'clickhouse-user-events',
  kafka_format = 'JSONEachRow',
  kafka_num_consumers = 1;

CREATE TABLE IF NOT EXISTS dwh.user_events
(
  event_time DateTime,
  event_type String,
  user_id UInt64,
  source String
)
ENGINE = MergeTree
ORDER BY (event_time, user_id);

CREATE MATERIALIZED VIEW IF NOT EXISTS raw.mv_user_events_to_dwh
TO dwh.user_events
AS
SELECT event_time, event_type, user_id, source
FROM raw.user_events_queue;

CREATE TABLE IF NOT EXISTS dwh.orders_daily
(
  day Date,
  orders_count UInt64,
  users_count UInt64
)
ENGINE = ReplacingMergeTree
ORDER BY day;
