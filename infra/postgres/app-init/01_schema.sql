CREATE TABLE IF NOT EXISTS app_orders (
  id BIGSERIAL PRIMARY KEY,
  user_id BIGINT NOT NULL,
  product TEXT NOT NULL,
  amount NUMERIC(12,2) NOT NULL,
  status TEXT NOT NULL DEFAULT 'created',
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS user_profiles (
  user_id BIGINT PRIMARY KEY,
  country TEXT,
  segment TEXT,
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS csv_users (
  user_id BIGINT,
  email TEXT,
  city TEXT,
  imported_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS api_events (
  event_id BIGINT,
  event_type TEXT,
  user_id BIGINT,
  event_time TIMESTAMPTZ,
  imported_at TIMESTAMPTZ DEFAULT NOW()
);

ALTER TABLE app_orders REPLICA IDENTITY FULL;
ALTER TABLE user_profiles REPLICA IDENTITY FULL;
