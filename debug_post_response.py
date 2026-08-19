import httpx
from bs4 import BeautifulSoup
from scraper.client import DIRClient

client = DIRClient("https://www.dir.ca.gov/databases/das/pwaddrstart.asp")
html = client.fetch_county_trade("ALAMEDAA", "10")

print(f"[*] Response Length: {len(html)} bytes")

soup = BeautifulSoup(html, "html.parser")
tables = soup.find_all("table")
print(f"[*] Total Tables Found: {len(tables)}")

for idx, tbl in enumerate(tables):
    rows = tbl.find_all("tr")
    print(f"\n--- Table {idx} (Class: {tbl.get('class')}, Rows: {len(rows)}) ---")
    for r in rows[:4]:
        cells = [c.get_text(strip=True) for c in r.find_all(["td", "th"])]
        print(f"  Row: {cells}")