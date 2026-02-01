CREATE TABLE IF NOT EXISTS recipes (
    uid TEXT PRIMARY KEY,
    name TEXT,
    created TEXT,
    hash TEXT,
    photo TEXT,
    rating INTEGER,
    data JSON,
    last_synced_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
