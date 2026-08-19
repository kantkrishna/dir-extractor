# scraper/parser.py

# This file contains the parser code for extracting data

import hashlib
import re
from bs4 import BeautifulSoup

def generate_program_hash(name: str) -> str:
    """Deterministic primary key derived from the program name."""
    return hashlib.md5(name.strip().lower().encode("utf-8")).hexdigest()

def parse_html_to_records(html: str) -> list:
    soup = BeautifulSoup(html, "html.parser")
    records = []
    
    for table in soup.find_all("table"):
        # Skip the static sitewide footer offices table
        table_classes = table.get("class") or []
        if "offices" in table_classes:
            continue
        
        current_program = {}
        
        for row in table.find_all("tr"):
            cols = row.find_all(["td", "th"])
            if len(cols) < 2:
                continue
                
            label = cols[0].get_text(strip=True).lower()
            val = cols[1].get_text(separator=" ", strip=True)
            
            if not val:
                continue
                
            # 1. Capture Program Name and Address
            if "contact information" in label:
                # If a previous program block was already built, save it
                if current_program.get("name"):
                    records.append(current_program)
                    current_program = {}
                
                # Split Program Name from Street Address (first comma or newline delimiter)
                parts = [p.strip() for p in val.split(",") if p.strip()]
                if len(parts) > 1:
                    name = parts[0]
                    address = ", ".join(parts[1:])
                else:
                    name = val
                    address = val
                    
                current_program = {
                    "program_hash": generate_program_hash(name),
                    "name": name,
                    "address": address,
                    "phone": ""
                }
                
            # 2. Capture Phone Number
            elif "phone" in label and current_program:
                phone_match = re.search(r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', val)
                current_program["phone"] = phone_match.group(0) if phone_match else val

        # Append trailing program from the table
        if current_program.get("name"):
            records.append(current_program)

    return records