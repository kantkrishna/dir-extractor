-- db/schema.sql
-- This file contains the SQL schema for the database
-- and tables used to store data from the DIR website.

-- Extraction runs tracking
CREATE TABLE IF NOT EXISTS extraction_batch (
    batch_id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_date DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Program details snapshot tied to a specific batch
CREATE TABLE IF NOT EXISTS programs_snapshot (
    batch_id INTEGER,
    program_hash TEXT,
    name TEXT,
    address TEXT,
    phone TEXT,
    PRIMARY KEY (batch_id, program_hash),
    FOREIGN KEY(batch_id) REFERENCES extraction_batch(batch_id)
);

-- Many-to-many coverage mapping (County + Trade)
CREATE TABLE IF NOT EXISTS coverage_snapshot (
    batch_id INTEGER,
    program_hash TEXT,
    county_name TEXT,
    trade_name TEXT,
    PRIMARY KEY (batch_id, program_hash, county_name, trade_name),
    FOREIGN KEY(batch_id, program_hash) REFERENCES programs_snapshot(batch_id, program_hash)
);

-- Index for fast lookup by County and Trade
CREATE INDEX IF NOT EXISTS idx_coverage_lookup 
ON coverage_snapshot(county_name, trade_name);