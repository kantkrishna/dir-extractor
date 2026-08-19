# scraper/client.py

# This file contains the client code for making HTTP requests

import httpx
from urllib.parse import urljoin
from bs4 import BeautifulSoup

class DIRClient:
    def __init__(self, base_url: str = "https://www.dir.ca.gov/databases/das/pwaddrstart.asp"):
        self.base_url = base_url
        self.results_url = urljoin(base_url, "results_pwadd.asp")
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Referer": self.base_url
        }
        self.client = httpx.Client(headers=self.headers, follow_redirects=True, timeout=30.0)

    def fetch_county_trade(self, county: str, trade: str) -> str:
        """Submits the query to results_pwadd.asp via GET parameters."""
        params = {
            "varCounty": county,
            "varType": trade,
            "Submit": "Search"
        }
        
        response = self.client.get(self.results_url, params=params)
        response.raise_for_status()
        
        return response.text