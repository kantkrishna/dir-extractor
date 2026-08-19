import httpx
from bs4 import BeautifulSoup

url = "https://www.dir.ca.gov/databases/das/pwaddrstart.asp"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Origin": "https://www.dir.ca.gov",
    "Referer": url
}

with httpx.Client(headers=headers, follow_redirects=True) as client:
    # 1. Inspect the initial GET markup
    r_get = client.get(url)
    soup = BeautifulSoup(r_get.text, "html.parser")
    
    print("--- FORM INSPECTION ---")
    for idx, f in enumerate(soup.find_all("form")):
        action = f.get("action")
        method = f.get("method")
        has_county = bool(f.find("select", {"name": "varCounty"}))
        print(f"Form #{idx}: method='{method}', action='{action}', has_varCounty={has_county}")

    # 2. Test direct POST to the same page
    payload = {
        "varCounty": "ALAMEDAA",
        "varType": "10",
        "Submit": "Search"
    }
    
    # Add any hidden inputs found in the page
    for hidden in soup.find_all("input", type="hidden"):
        name = hidden.get("name")
        val = hidden.get("value", "")
        if name:
            payload[name] = val
            
    print(f"\n[*] Submitting POST to: {url}")
    print(f"[*] Payload: {payload}")
    
    r_post = client.post(url, data=payload)
    soup_post = BeautifulSoup(r_post.text, "html.parser")
    tables_post = soup_post.find_all("table")
    print(f"[*] Result Status: {r_post.status_code}")
    print(f"[*] Total Tables in Response: {len(tables_post)}")
    
    for idx, tbl in enumerate(tables_post):
        first_row = tbl.find("tr")
        cells = [c.get_text(strip=True) for c in first_row.find_all(["td", "th"])] if first_row else []
        print(f"  Table #{idx} Header: {cells}")