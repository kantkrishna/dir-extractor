# diff_engine/comparator.py

# This file contains the comparator code for comparing two lists

from db.database import DIRDatabase

def generate_diff_report(db: DIRDatabase, baseline_batch: int, new_batch: int):
    diff = db.compare_batches(baseline_batch, new_batch)
    
    print("\n" + "="*60)
    print(f" 30-DAY DIFF REPORT (Batch {baseline_batch} vs Batch {new_batch})")
    print("="*60)
    
    print(f"\n[+] ADDED RECORDS ({len(diff['added'])}):")
    for r in diff['added']:
        print(f"  - {r['name']} ({r['county_name']} / {r['trade_name']})")
        
    print(f"\n[-] REMOVED RECORDS ({len(diff['removed'])}):")
    for r in diff['removed']:
        print(f"  - {r['name']} ({r['county_name']} / {r['trade_name']})")
        
    print(f"\n[~] CHANGED RECORDS ({len(diff['changed'])}):")
    for r in diff['changed']:
        print(f"  - {r['name']}\n      Phone:   {r['old_phone']} -> {r['new_phone']}\n      Address: {r['old_address']} -> {r['new_address']}")
        
    print(f"\n[=] UNCHANGED RECORDS ({diff['unchanged_count']})")
    print("="*60 + "\n")