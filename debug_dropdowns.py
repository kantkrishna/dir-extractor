import httpx
from bs4 import BeautifulSoup

def run_diagnostics():
    url = "https://www.dir.ca.gov/databases/das/pwaddrstart.asp"
    print(f"[*] Fetching live form from {url}...\n")
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    
    with httpx.Client(headers=headers, follow_redirects=True) as client:
        response = client.get(url)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        print("--- ALL DROPDOWNS FOUND ON THE PAGE ---")
        selects = soup.find_all('select')
        
        if not selects:
            print("No dropdowns found! The page might be blocking the request.")
            return
            
        for select in selects:
            field_name = select.get('name', 'UNKNOWN_NAME')
            print(f"\n[+] Field Name: '{field_name}'")
            
            options = select.find_all('option')
            count = 0
            for opt in options:
                val = opt.get('value', '').strip()
                text = opt.text.strip()
                if val and val != "0": # Skip empty default options
                    print(f"    -> Visible Text: '{text}' | REQUIRED PAYLOAD: '{val}'")
                    count += 1
                if count >= 5: # Print only the first 5 to keep the terminal clean
                    print("    -> ... (more options available)")
                    break

if __name__ == "__main__":
    run_diagnostics()