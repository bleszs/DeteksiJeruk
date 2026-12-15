-- Private schema: all access is through the authenticated application backend.
-- Run with the database owner via Session pooler. Does not alter existing public tables.
CREATE SCHEMA IF NOT EXISTS jeruk;
CREATE TABLE IF NOT EXISTS jeruk.settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS jeruk.clients (token_hash TEXT PRIMARY KEY, expires DOUBLE PRECISION NOT NULL);
CREATE TABLE IF NOT EXISTS jeruk.analyses (
    id TEXT PRIMARY KEY, client TEXT NOT NULL, created DOUBLE PRECISION NOT NULL,
    payload TEXT NOT NULL, committed INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS jeruk.events (
    sequence BIGSERIAL PRIMARY KEY, event_id TEXT UNIQUE NOT NULL,
    analysis_id TEXT UNIQUE NOT NULL, session_id TEXT NOT NULL,
    class_name TEXT, committed_at TEXT NOT NULL, payload TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS jeruk.calibrations (id TEXT PRIMARY KEY, payload TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS jeruk.captures (id TEXT PRIMARY KEY, payload TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS jeruk_events_class ON jeruk.events(class_name);
CREATE INDEX IF NOT EXISTS jeruk_analyses_created ON jeruk.analyses(created);
ALTER TABLE jeruk.settings ENABLE ROW LEVEL SECURITY;
ALTER TABLE jeruk.clients ENABLE ROW LEVEL SECURITY;
ALTER TABLE jeruk.analyses ENABLE ROW LEVEL SECURITY;
ALTER TABLE jeruk.events ENABLE ROW LEVEL SECURITY;
ALTER TABLE jeruk.calibrations ENABLE ROW LEVEL SECURITY;
ALTER TABLE jeruk.captures ENABLE ROW LEVEL SECURITY;
-- No anon/authenticated policies: these tables are intentionally server-only.
