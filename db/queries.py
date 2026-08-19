# db/queries.py

# This file contains SQL queries used for database operations.

# Batch operations
INSERT_BATCH = "INSERT INTO extraction_batch DEFAULT VALUES;"

INSERT_PROGRAM = """
INSERT INTO programs_snapshot (batch_id, program_hash, name, address, phone)
VALUES (?, ?, ?, ?, ?)
ON CONFLICT(batch_id, program_hash) DO NOTHING;
"""

INSERT_COVERAGE = """
INSERT INTO coverage_snapshot (batch_id, program_hash, county_name, trade_name)
VALUES (?, ?, ?, ?)
ON CONFLICT(batch_id, program_hash, county_name, trade_name) DO NOTHING;
"""

# Change Data Capture (CDC) Queries
DIFF_ADDED = """
SELECT c2.program_hash, p2.name, c2.county_name, c2.trade_name
FROM coverage_snapshot c2
JOIN programs_snapshot p2 
  ON c2.program_hash = p2.program_hash AND c2.batch_id = p2.batch_id
WHERE c2.batch_id = ?
  AND NOT EXISTS (
      SELECT 1 FROM coverage_snapshot c1 
      WHERE c1.batch_id = ? 
        AND c1.program_hash = c2.program_hash 
        AND c1.county_name = c2.county_name 
        AND c1.trade_name = c2.trade_name
  );
"""

DIFF_REMOVED = """
SELECT c1.program_hash, p1.name, c1.county_name, c1.trade_name
FROM coverage_snapshot c1
JOIN programs_snapshot p1 
  ON c1.program_hash = p1.program_hash AND c1.batch_id = p1.batch_id
WHERE c1.batch_id = ?
  AND NOT EXISTS (
      SELECT 1 FROM coverage_snapshot c2 
      WHERE c2.batch_id = ? 
        AND c2.program_hash = c1.program_hash 
        AND c2.county_name = c1.county_name 
        AND c2.trade_name = c1.trade_name
  );
"""

DIFF_CHANGED = """
SELECT p1.name, c1.county_name, c1.trade_name, 
       p1.phone AS old_phone, p2.phone AS new_phone,
       p1.address AS old_address, p2.address AS new_address
FROM coverage_snapshot c1
JOIN programs_snapshot p1 
  ON c1.program_hash = p1.program_hash AND c1.batch_id = p1.batch_id
JOIN coverage_snapshot c2 
  ON c1.program_hash = c2.program_hash 
 AND c1.county_name = c2.county_name 
 AND c1.trade_name = c2.trade_name
JOIN programs_snapshot p2 
  ON c2.program_hash = p2.program_hash AND c2.batch_id = p2.batch_id
WHERE c1.batch_id = ? AND c2.batch_id = ?
  AND (p1.phone != p2.phone OR p1.address != p2.address);
"""

DIFF_UNCHANGED_COUNT = """
SELECT COUNT(*) AS count
FROM coverage_snapshot c1
JOIN programs_snapshot p1 
  ON c1.program_hash = p1.program_hash AND c1.batch_id = p1.batch_id
JOIN coverage_snapshot c2 
  ON c1.program_hash = c2.program_hash 
 AND c1.county_name = c2.county_name 
 AND c1.trade_name = c2.trade_name
JOIN programs_snapshot p2 
  ON c2.program_hash = p2.program_hash AND c2.batch_id = p2.batch_id
WHERE c1.batch_id = ? AND c2.batch_id = ?
  AND p1.phone = p2.phone AND p1.address = p2.address;
"""

# Example lookup query for the client
LOOKUP_BY_COUNTY_TRADE = """
SELECT p.name, p.address, p.phone, c.county_name, c.trade_name
FROM programs_snapshot p
JOIN coverage_snapshot c 
  ON p.program_hash = c.program_hash AND p.batch_id = c.batch_id
WHERE c.batch_id = ? AND c.county_name = ? AND c.trade_name = ?;
"""