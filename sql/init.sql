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
