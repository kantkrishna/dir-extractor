# main.py

# This file is the entry point of the application. It initializes
# the database and client, defines the target counties and
# calls the comparison function to generate a diff report.

import copy
from config import Config
from db.database import DIRDatabase
from scraper.client import DIRClient
from scraper.parser import parse_html_to_records
from diff_engine.comparator import generate_diff_report

def main():
    print("[*] Initializing Database and Client...")
    db = DIRDatabase(Config.DB_PATH)
    client = DIRClient(Config.DIR_TARGET_URL)
    
    targets = [
        {"county": "ALAMEDAA", "trade": "10"},
        {"county": "ALPINEC",  "trade": "08"}
    ]
    
    # --- PHASE 1: Baseline Extraction ---
    print("\n[*] Starting Baseline Extraction (Batch 1)...")
    batch_1_id = db.create_batch()
    
    for t in targets:
        print(f"  -> Fetching {t['county']} / {t['trade']}...")
        html = client.fetch_county_trade(t["county"], t["trade"])
        records = parse_html_to_records(html)
        print(f"     Parsed {len(records)} live records.")
        
        for r in records:
            db.insert_program(batch_1_id, r["program_hash"], r["name"], r["address"], r["phone"])
            db.insert_coverage(batch_1_id, r["program_hash"], t["county"], t["trade"])
            
    print(f"[+] Batch {batch_1_id} complete.")
    
    # --- PHASE 2: Verification Extraction (With Injected CDC Delta) ---
    print("\n[*] Simulating 30-Day Delay...")
    print("[*] Starting Verification Extraction (Batch 2) with injected changes...")
    batch_2_id = db.create_batch()
    
    for t in targets:
        html = client.fetch_county_trade(t["county"], t["trade"])
        records = parse_html_to_records(html)
        records_copy = copy.deepcopy(records)
        
        # Inject mutations matching the exact target keys
        if t["county"] == "ALAMEDAA" and len(records_copy) > 0:
            # 1. CHANGED: Modify contact phone on first live record
            records_copy[0]["phone"] = "(510) 555-0199 [UPDATED]"
            
            # 2. ADDED: Introduce a synthetic new apprenticeship program
            records_copy.append({
                "program_hash": "synth_hash_alameda_001",
                "name": "Northern California Regional Carpenters Training Center",
                "address": "1000 Precision Way, Suite A, Oakland, CA 94601",
                "phone": "(510) 555-9988"
            })
            
        if t["county"] == "ALPINEC" and len(records_copy) > 0:
            # 3. REMOVED: Drop the last program to simulate de-registration
            records_copy.pop()
            
        for r in records_copy:
            db.insert_program(batch_2_id, r["program_hash"], r["name"], r["address"], r["phone"])
            db.insert_coverage(batch_2_id, r["program_hash"], t["county"], t["trade"])
            
    print(f"[+] Batch {batch_2_id} complete.")
    
    # --- PHASE 3: Diff Generation ---
    generate_diff_report(db, batch_1_id, batch_2_id)

if __name__ == "__main__":
    main()