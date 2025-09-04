-- Enhanced Machine Metrics for APMS Machine View
-- Migration 0002: Add comprehensive machine monitoring and analytics

-- Machine Performance and Timer Metrics
CREATE TABLE IF NOT EXISTS machine_timers (
  id        SERIAL PRIMARY KEY,
  ts        timestamptz NOT NULL DEFAULT NOW(),
  site_id   text        NOT NULL,
  edge_id   text        NOT NULL,
  machine_id text       NOT NULL,
  machine_name text     NOT NULL,
  machine_type text     NOT NULL,  -- 'Radial Press', 'Wire Cage', 'Exterior', 'Steel'
  status    text        NOT NULL,  -- 'Running', 'Idle', 'Maintenance', 'Stopped'
  operator  text,
  
  -- Production metrics
  units_produced integer DEFAULT 0,
  tons_produced numeric(10,3) DEFAULT 0,
  units_per_hour numeric(8,2) DEFAULT 0,
  tons_per_hour numeric(8,3) DEFAULT 0,
  attainment_pct numeric(5,2) DEFAULT 0,
  
  -- Time tracking
  production_time_seconds integer DEFAULT 0,
  loss_time_seconds integer DEFAULT 0,
  total_hours integer DEFAULT 0,
  
  -- Performance indicators
  pulse_rate integer,
  temperature_c numeric(5,2),
  vibration_level text,  -- 'Low', 'Normal', 'High'
  quality_rating text,   -- 'High', 'Medium', 'Low', 'N/A'
  
  -- Health and maintenance
  health_score_pct numeric(5,2),
  last_maintenance_date date,
  next_maintenance_date date,
  
  -- Current stock/material
  current_stock text,
  stock_condition text DEFAULT 'OK'
);

-- Environmental Monitoring (Humidity, Weather, Temperature)
CREATE TABLE IF NOT EXISTS environmental_sensors (
  id        SERIAL PRIMARY KEY,
  ts        timestamptz NOT NULL DEFAULT NOW(),
  site_id   text        NOT NULL,
  sensor_id text        NOT NULL,
  sensor_name text      NOT NULL,
  sensor_type text      NOT NULL,  -- 'HUM', 'TEMP', 'WEATHER'
  location  text        NOT NULL,  -- 'Pipe and Box', 'Precast', 'Exterior', 'Steel'
  
  -- Humidity metrics
  humidity_pct numeric(5,2),
  dew_point_c numeric(5,2),
  moisture_condition text, -- 'Optimal', 'Humid', 'Dry'
  
  -- Temperature metrics
  temperature_c numeric(5,2),
  min_temp_c numeric(5,2),
  max_temp_c numeric(5,2),
  
  -- Weather metrics
  weather_condition text,
  rain_snow_pct numeric(5,2) DEFAULT 0,
  
  last_updated timestamptz DEFAULT NOW(),
  status text DEFAULT 'active'  -- 'active', 'maintenance', 'offline'
);

-- Material Inventory and Stock Management
CREATE TABLE IF NOT EXISTS material_inventory (
  id        SERIAL PRIMARY KEY,
  ts        timestamptz NOT NULL DEFAULT NOW(),
  site_id   text        NOT NULL,
  material_code text     NOT NULL,
  material_name text     NOT NULL,
  material_type text     NOT NULL,  -- 'SPECIALLessThanBoxCulvert', 'Steel', 'Concrete', etc.
  
  current_stock integer NOT NULL,
  stock_unit text       NOT NULL,  -- 'pcs', 'tons', 'drums'
  condition text        NOT NULL DEFAULT 'OK',  -- 'OK', 'Low', 'Compromised'
  aging_days integer    DEFAULT 0,
  
  reorder_point integer,
  inbound_eta date,
  alert_level text,     -- 'Quality Risk', 'Reorder Soon', NULL
  
  supplier text,
  location text,
  cost_per_unit numeric(10,2)
);

-- AI Analysis and Batch Metrics
CREATE TABLE IF NOT EXISTS ai_batch_analysis (
  id        SERIAL PRIMARY KEY,
  ts        timestamptz NOT NULL DEFAULT NOW(),
  site_id   text        NOT NULL,
  batch_id  text        NOT NULL,
  
  -- Key batch metrics
  moisture_pct numeric(5,2),
  moisture_status text,    -- 'Optimal', 'High', 'Low'
  temperature_c numeric(5,2),
  temperature_status text, -- 'Optimal', 'High', 'Low'
  supply_rate_pct numeric(5,2),
  supply_status text,      -- 'Optimal', 'Low'
  quality_variance_pct numeric(5,2),
  quality_status text,     -- 'Optimal', 'Poor'
  
  -- Analysis results
  overall_score numeric(5,2),
  recommendations text,
  detected_issues jsonb DEFAULT '[]'::jsonb,
  actions_taken jsonb DEFAULT '[]'::jsonb
);

-- Machine Tracker Events (Detailed Event Logging)
CREATE TABLE IF NOT EXISTS machine_tracker_events (
  id        SERIAL PRIMARY KEY,
  ts        timestamptz NOT NULL,
  site_id   text        NOT NULL,
  machine_id text       NOT NULL,
  event_type text       NOT NULL,  -- 'machine', 'model', 'maintenance', 'alert'
  event_name text       NOT NULL,  -- 'Machine Start', 'Create unit', 'Machine Error', etc.
  event_description text,
  
  -- Event details
  severity text,          -- 'info', 'warning', 'error', 'critical'
  operator text,
  duration_minutes integer,
  
  -- Related data
  production_impact boolean DEFAULT false,
  maintenance_required boolean DEFAULT false,
  resolved_at timestamptz,
  resolution_notes text
);

-- Performance Alerts and Recommendations
CREATE TABLE IF NOT EXISTS performance_alerts (
  id        SERIAL PRIMARY KEY,
  ts        timestamptz NOT NULL DEFAULT NOW(),
  site_id   text        NOT NULL,
  machine_id text       NOT NULL,
  machine_part text,     -- 'Motor', 'Gearbox', 'Hydraulics', 'Controller', etc.
  
  issue text            NOT NULL,
  recommendation text   NOT NULL,
  severity text         NOT NULL,  -- 'High', 'Medium', 'Low'
  timeline text,        -- '1 week', '2 weeks', '3 days', etc.
  
  status text           DEFAULT 'open',  -- 'open', 'in_progress', 'resolved', 'dismissed'
  assigned_to text,
  priority_score integer DEFAULT 0,
  
  resolved_at timestamptz,
  resolution_notes text
);

-- Live Activity Logs
CREATE TABLE IF NOT EXISTS live_activity_log (
  id        SERIAL PRIMARY KEY,
  ts        timestamptz NOT NULL DEFAULT NOW(),
  site_id   text        NOT NULL,
  machine_id text,
  log_level text        NOT NULL,  -- 'INFO', 'SUCCESS', 'WARN', 'ALERT', 'ERROR'
  event_name text       NOT NULL,
  event_description text NOT NULL,
  
  -- Context information
  shift_info text,
  operator text,
  system_component text,
  
  -- Metrics at time of log
  temperature_c numeric(5,2),
  vibration_level text,
  production_rate numeric(8,2),
  
  acknowledged boolean DEFAULT false,
  acknowledged_by text,
  acknowledged_at timestamptz
);

-- Production Orders and Status
CREATE TABLE IF NOT EXISTS production_orders (
  id        SERIAL PRIMARY KEY,
  ts        timestamptz NOT NULL DEFAULT NOW(),
  site_id   text        NOT NULL,
  order_id  text        NOT NULL UNIQUE,
  order_type text       NOT NULL,  -- 'Carbon', 'Rubber', 'Pipe', 'Granite'
  
  total_quantity integer NOT NULL,
  in_progress_quantity integer DEFAULT 0,
  completed_quantity integer DEFAULT 0,
  
  start_date timestamptz,
  target_completion_date timestamptz,
  actual_completion_date timestamptz,
  
  status text           DEFAULT 'pending',  -- 'pending', 'in_progress', 'completed', 'cancelled'
  priority text         DEFAULT 'normal',   -- 'low', 'normal', 'high', 'critical'
  assigned_machines text[],
  
  quality_requirements jsonb DEFAULT '{}'::jsonb,
  special_instructions text
);

-- Machine Quality Metrics (Detailed)
CREATE TABLE IF NOT EXISTS machine_quality_metrics (
  id        SERIAL PRIMARY KEY,
  ts        timestamptz NOT NULL DEFAULT NOW(),
  site_id   text        NOT NULL,
  machine_id text       NOT NULL,
  
  -- Quality measurements
  defect_rate_pct numeric(8,4) DEFAULT 0,
  error_count_per_hour numeric(8,2) DEFAULT 0,
  scrap_rate_pct numeric(8,4) DEFAULT 0,
  
  -- Performance indicators
  accuracy_pct numeric(5,2),
  processing_time_ms numeric(10,2),
  frame_rate_fps numeric(5,2),
  
  -- Temperature and environmental
  batch_temp_f numeric(5,2),
  temp_variance_from_ideal_pct numeric(5,2),
  
  -- Overall scores
  quality_score numeric(5,2),
  performance_index numeric(5,2),
  reliability_score numeric(5,2)
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_machine_timers_ts ON machine_timers (ts DESC);
CREATE INDEX IF NOT EXISTS idx_machine_timers_machine ON machine_timers (machine_id, ts DESC);
CREATE INDEX IF NOT EXISTS idx_machine_timers_status ON machine_timers (status);

CREATE INDEX IF NOT EXISTS idx_environmental_sensors_ts ON environmental_sensors (ts DESC);
CREATE INDEX IF NOT EXISTS idx_environmental_sensors_location ON environmental_sensors (location, sensor_type);

CREATE INDEX IF NOT EXISTS idx_material_inventory_condition ON material_inventory (condition);
CREATE INDEX IF NOT EXISTS idx_material_inventory_reorder ON material_inventory (current_stock, reorder_point);

CREATE INDEX IF NOT EXISTS idx_machine_tracker_events_ts ON machine_tracker_events (ts DESC);
CREATE INDEX IF NOT EXISTS idx_machine_tracker_events_machine ON machine_tracker_events (machine_id, ts DESC);

CREATE INDEX IF NOT EXISTS idx_performance_alerts_status ON performance_alerts (status, severity);
CREATE INDEX IF NOT EXISTS idx_performance_alerts_machine ON performance_alerts (machine_id, status);

CREATE INDEX IF NOT EXISTS idx_live_activity_log_ts ON live_activity_log (ts DESC);
CREATE INDEX IF NOT EXISTS idx_live_activity_log_level ON live_activity_log (log_level);

CREATE INDEX IF NOT EXISTS idx_production_orders_status ON production_orders (status, priority);

CREATE INDEX IF NOT EXISTS idx_machine_quality_metrics_ts ON machine_quality_metrics (ts DESC);
CREATE INDEX IF NOT EXISTS idx_machine_quality_metrics_machine ON machine_quality_metrics (machine_id, ts DESC);