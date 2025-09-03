CREATE TABLE IF NOT EXISTS metrics_raw (
  ts        timestamptz NOT NULL,
  site_id   text        NOT NULL,
  edge_id   text        NOT NULL,
  source    text        NOT NULL,   -- 'plc' or 'vision'
  name      text        NOT NULL,
  val_num   double precision,
  val_text  text,
  unit      text
);

-- Add UNIQUE constraint to support ON CONFLICT in inserts
-- Note: PostgreSQL doesn't support IF NOT EXISTS for ALTER TABLE ADD CONSTRAINT
-- This will run once during database initialization
ALTER TABLE metrics_raw ADD CONSTRAINT unique_metric UNIQUE (ts, site_id, edge_id, source, name);

CREATE INDEX IF NOT EXISTS idx_metrics_time   ON metrics_raw (ts DESC);
CREATE INDEX IF NOT EXISTS idx_metrics_lookup ON metrics_raw (site_id, edge_id, name, ts DESC);

-- Enhanced tables for AI Operations and Downtime Analysis
CREATE TABLE IF NOT EXISTS machine_logs (
  id        SERIAL PRIMARY KEY,
  ts        timestamptz NOT NULL,
  site_id   text        NOT NULL,
  edge_id   text        NOT NULL,
  machine_id text       NOT NULL,
  log_level text        NOT NULL,  -- INFO, WARNING, ERROR, CRITICAL
  message   text        NOT NULL,
  component text,       -- e.g., 'vision_system', 'plc', 'edge_device'
  details   jsonb       -- additional structured data
);

CREATE TABLE IF NOT EXISTS production_rates (
  id        SERIAL PRIMARY KEY,
  ts        timestamptz NOT NULL,
  site_id   text        NOT NULL,
  edge_id   text        NOT NULL,
  machine_id text       NOT NULL,
  production_rate numeric(10,2),  -- e.g., 90.4 for Seguin
  efficiency_pct numeric(5,2),    -- efficiency percentage
  target_rate    numeric(10,2),
  actual_rate    numeric(10,2),
  downtime_minutes integer DEFAULT 0
);

CREATE TABLE IF NOT EXISTS inference_reports (
  id        SERIAL PRIMARY KEY,
  ts        timestamptz NOT NULL,
  site_id   text        NOT NULL,
  edge_id   text        NOT NULL,
  model_name text       NOT NULL,  -- e.g., 'YOLOv5', 'Mask R-CNN'
  inference_type text   NOT NULL,  -- 'object_detection', 'defect_detection', 'hazard_detection'
  severity  text        NOT NULL,  -- 'Critical', 'High', 'Medium', 'Low'
  confidence numeric(5,3),  -- confidence score 0.000-1.000
  details   jsonb       -- bounding boxes, classifications, etc.
);

CREATE TABLE IF NOT EXISTS camera_status (
  id        SERIAL PRIMARY KEY,
  ts        timestamptz NOT NULL,
  site_id   text        NOT NULL,
  edge_id   text        NOT NULL,
  camera_id text        NOT NULL,
  status    text        NOT NULL,  -- 'online', 'offline', 'maintenance'
  fps       numeric(5,2),
  resolution text,     -- e.g., '1920x1080'
  last_seen timestamptz
);

CREATE TABLE IF NOT EXISTS downtime_events (
  id        SERIAL PRIMARY KEY,
  ts_start  timestamptz NOT NULL,
  ts_end    timestamptz,
  site_id   text        NOT NULL,
  edge_id   text        NOT NULL,
  machine_id text       NOT NULL,
  reason_category text NOT NULL,  -- 'maintenance', 'failure', 'operator_error', etc.
  reason_details text,
  duration_minutes integer,
  severity  text,      -- 'minor', 'major', 'critical'
  resolved  boolean DEFAULT false
);

CREATE TABLE IF NOT EXISTS system_alerts (
  id        SERIAL PRIMARY KEY,
  ts        timestamptz NOT NULL,
  site_id   text        NOT NULL,
  edge_id   text        NOT NULL,
  alert_type text       NOT NULL,  -- 'cpu_high', 'memory_low', 'disk_io', 'inference_failure'
  severity  text        NOT NULL,  -- 'info', 'warning', 'error', 'critical'
  message   text        NOT NULL,
  acknowledged boolean DEFAULT false,
  resolved_ts timestamptz
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_machine_logs_ts ON machine_logs (ts DESC);
CREATE INDEX IF NOT EXISTS idx_machine_logs_level ON machine_logs (log_level);
CREATE INDEX IF NOT EXISTS idx_production_rates_ts ON production_rates (ts DESC);
CREATE INDEX IF NOT EXISTS idx_inference_reports_ts ON inference_reports (ts DESC);
CREATE INDEX IF NOT EXISTS idx_inference_reports_severity ON inference_reports (severity);
CREATE INDEX IF NOT EXISTS idx_camera_status_ts ON camera_status (ts DESC);
CREATE INDEX IF NOT EXISTS idx_downtime_events_ts ON downtime_events (ts_start DESC);
CREATE INDEX IF NOT EXISTS idx_system_alerts_ts ON system_alerts (ts DESC);
CREATE INDEX IF NOT EXISTS idx_system_alerts_type ON system_alerts (alert_type);
