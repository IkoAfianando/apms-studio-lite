-- Initial schema for APMS Studio Lite

CREATE TABLE IF NOT EXISTS production_site (
  id SERIAL PRIMARY KEY,
  name TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS machine (
  id SERIAL PRIMARY KEY,
  code TEXT UNIQUE,
  name TEXT NOT NULL,
  site_id INTEGER REFERENCES production_site(id) ON DELETE SET NULL,
  type TEXT,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS camera (
  id SERIAL PRIMARY KEY,
  camera_id TEXT UNIQUE NOT NULL,
  site_id INTEGER REFERENCES production_site(id) ON DELETE SET NULL,
  status TEXT NOT NULL DEFAULT 'online',
  last_seen TIMESTAMP WITH TIME ZONE
);

CREATE TABLE IF NOT EXISTS event (
  id SERIAL PRIMARY KEY,
  timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
  event_type TEXT NOT NULL,
  operator TEXT,
  serviced_by TEXT,
  machine_id INTEGER REFERENCES machine(id) ON DELETE SET NULL,
  meta JSONB DEFAULT '{}'::jsonb
);

CREATE INDEX IF NOT EXISTS idx_event_timestamp ON event(timestamp);
CREATE INDEX IF NOT EXISTS idx_event_event_type ON event(event_type);

CREATE TABLE IF NOT EXISTS incident (
  id SERIAL PRIMARY KEY,
  machine_id INTEGER REFERENCES machine(id) ON DELETE SET NULL,
  category TEXT NOT NULL,
  severity TEXT NOT NULL,
  status TEXT NOT NULL,
  start_time TIMESTAMP WITH TIME ZONE NOT NULL,
  end_time TIMESTAMP WITH TIME ZONE,
  description TEXT,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_incident_start_time ON incident(start_time);
CREATE INDEX IF NOT EXISTS idx_incident_status ON incident(status);

CREATE TABLE IF NOT EXISTS inference (
  id SERIAL PRIMARY KEY,
  machine_id INTEGER REFERENCES machine(id) ON DELETE SET NULL,
  model_name TEXT NOT NULL,
  model_version TEXT,
  severity TEXT,
  detection TEXT,
  summary TEXT,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_inference_created_at ON inference(created_at);

CREATE TABLE IF NOT EXISTS etl_run (
  id SERIAL PRIMARY KEY,
  job_name TEXT NOT NULL,
  status TEXT NOT NULL,
  started_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  finished_at TIMESTAMP WITH TIME ZONE,
  meta JSONB DEFAULT '{}'::jsonb
);

CREATE TABLE IF NOT EXISTS production_metric (
  id SERIAL PRIMARY KEY,
  site_id INTEGER REFERENCES production_site(id) ON DELETE CASCADE,
  period TEXT NOT NULL, -- daily, monthly, growth
  metric TEXT NOT NULL, -- accuracy, rate, etc.
  value NUMERIC NOT NULL,
  recorded_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- seed sites
INSERT INTO production_site(name) VALUES ('Seguin') ON CONFLICT DO NOTHING;
INSERT INTO production_site(name) VALUES ('Gunter') ON CONFLICT DO NOTHING;
INSERT INTO production_site(name) VALUES ('Conroe') ON CONFLICT DO NOTHING;
