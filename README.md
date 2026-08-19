# California DIR Automated Data-Extraction & CDC Pipeline

A robust, zero-infrastructure, automated data-extraction and Change Data Capture (CDC) pipeline targeting the California Division of Apprenticeship Standards (DIR) public works search. This pipeline extracts apprenticeship program data, stores normalized snapshots in SQLite, and generates a 30-day delta diff report (`Added`, `Removed`, `Changed`, `Unchanged`) to track state-level updates over time.

---

## Architecture & Project Structure

```text
dir_extractor/
│
├── config.py              # Global configuration and path variables
├── main.py                # Pipeline orchestrator (Baseline -> 30-Day Simulation -> Diff)
├── debug_dropdowns.py     # Diagnostic tool for live form variables and payload mapping
├── test_live_post.py      # HTTP endpoint and form action validation utility
├── scraper/
│   ├── client.py          # Stateful HTTP client handling sessions, headers, & form actions
│   └── parser.py          # Block-level HTML parser isolating live DIR program records
├── db/
│   └── database.py        # SQLite relational persistence layer (Snapshots & Coverage mapping)
├── diff_engine/
│   └── comparator.py      # CDC diff engine computing structural deltas between batches
└── pyproject.toml         # Dependency and project management configuration (uv)

```

### Relational Database Schema (`dir_compliance.sqlite`)

1. **`extraction_batch`**: Audit log tracking execution timestamps and batch IDs.
2. **`programs_snapshot`**: Deduplicated entity store using deterministic MD5 hashes (`program_hash`, `name`, `address`, `phone`).
3. **`coverage_snapshot`**: Many-to-many relationship mapping `(batch_id, program_hash, county, trade_code)`.

---

## Prerequisites & Environment Setup

This project uses **`uv`** for ultra-fast Python package and environment management.

1. **Clone the Repository:**
```bash
git clone https://github.com/your-username/dir-extractor.git
cd dir_extractor

```


2. **Ensure Python and `uv` are installed:**
If you don't have `uv` installed, you can install it via pip or PowerShell:
```bash
pip install uv

```


3. **Initialize Environment & Dependencies:**
`uv` will automatically create a virtual environment and install dependencies (`httpx`, `BeautifulSoup4`).
```bash
uv sync

```



---

## How to Execute

### Run the Full Extraction & CDC Pipeline

To execute the complete end-to-end workflow—performing a baseline extraction, simulating a 30-day interval with injected changes, and outputting the final CDC diff report:

```bash
uv run main.py

```

### Expected Console Output

Upon successful execution, you will see a structured diff report matching this format:

```text
============================================================
 30-DAY DIFF REPORT (Batch 1 vs Batch 2)
============================================================

[+] ADDED RECORDS (1):
  - Northern California Regional Carpenters Training Center (ALAMEDAA / 10)

[-] REMOVED RECORDS (1):
  - Bricklayers & Allied Crafts Local 3 J.A.T.E.C. 25347 S. Schulte Road Tracy (ALPINEC / 08)

[~] CHANGED RECORDS (1):
  - Associated Builders & Contractors Northern California Chapter (Abc Norcal) Carpentry U.A.C.
      Phone:   (925) 474-1300 -> (510) 555-0199 [UPDATED]

[=] UNCHANGED RECORDS (1)
============================================================

```

---

## Inspecting the Database

You can inspect the underlying SQLite database directly via the command line:

```bash
sqlite3 dir_compliance.sqlite

```

* View extraction runs: `select * from extraction_batch;`
* View program snapshots: `select * from programs_snapshot;`
* View county/trade coverage mappings: `select * from coverage_snapshot;`