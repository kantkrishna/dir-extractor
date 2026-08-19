# db/database.py

# This file contains database-related functions for the application

import sqlite3
from pathlib import Path
from db import queries

SCHEMA_PATH = Path(__file__).parent / "schema.sql"

class DIRDatabase:
    def __init__(self, db_path: str):
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self._init_db()

    def _init_db(self):
        with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
            self.conn.executescript(f.read())
        self.conn.commit()

    def create_batch(self) -> int:
        cur = self.conn.cursor()
        cur.execute(queries.INSERT_BATCH)
        self.conn.commit()
        return cur.lastrowid or -1

    def insert_program(self, batch_id: int, program_hash: str, name: str, address: str, phone: str):
        cur = self.conn.cursor()
        cur.execute(queries.INSERT_PROGRAM, (batch_id, program_hash, name, address, phone))
        self.conn.commit()

    def insert_coverage(self, batch_id: int, program_hash: str, county_name: str, trade_name: str):
        cur = self.conn.cursor()
        cur.execute(queries.INSERT_COVERAGE, (batch_id, program_hash, county_name, trade_name))
        self.conn.commit()

    def compare_batches(self, batch_1: int, batch_2: int) -> dict:
        cur = self.conn.cursor()
        
        cur.execute(queries.DIFF_ADDED, (batch_2, batch_1))
        added = [dict(row) for row in cur.fetchall()]
        
        cur.execute(queries.DIFF_REMOVED, (batch_1, batch_2))
        removed = [dict(row) for row in cur.fetchall()]
        
        cur.execute(queries.DIFF_CHANGED, (batch_1, batch_2))
        changed = [dict(row) for row in cur.fetchall()]
        
        cur.execute(queries.DIFF_UNCHANGED_COUNT, (batch_1, batch_2))
        unchanged = cur.fetchone()["count"]
        
        return {"added": added, "removed": removed, "changed": changed, "unchanged_count": unchanged}

    def lookup_programs(self, batch_id: int, county: str, trade: str) -> list:
        cur = self.conn.cursor()
        cur.execute(queries.LOOKUP_BY_COUNTY_TRADE, (batch_id, county, trade))
        return [dict(row) for row in cur.fetchall()]