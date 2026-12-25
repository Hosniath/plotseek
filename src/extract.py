import json
import time 

from pathlib import Path

import requests 

API_URL = "https://api.tvmaze.com/shows"
RAW_DIR = Path("data/raw")
FIRST_PAGE = 200
LAST_PAGE = 240

def fetch_page(page: int) -> list:
    response = requests.get(API_URL, params={"page": page}, timeout=10)
    response.raise_for_status()
    return response.json()

def main() -> None: 
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for page in range(FIRST_PAGE, LAST_PAGE + 1):
        path = RAW_DIR / f"shows_page_{page}.json"
        if path.exists():
            print(f"Page {page}: déjà là")
            continue

        shows = fetch_page(page)
        path.write_text(json.dumps(shows, ensure_ascii=False), encoding="utf-8")
        print(f"Page {page} : {len(shows)} séries")
        time.sleep(0.5)

if __name__ == "__main__":
    main()