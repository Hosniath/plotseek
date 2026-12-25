import json
import time
from pathlib import Path

import requests

RAW_DIR = Path("data/raw/episodes")
RAW_DIR.mkdir(parents=True, exist_ok=True)

shows = json.loads(Path("data/processed/shows.json").read_text(encoding="utf-8"))

for position, show in enumerate(shows, start=1):
    path = RAW_DIR / f"{show['id']}.json"
    if path.exists():
        continue

    response = requests.get(f"https://api.tvmaze.com/shows/{show['id']}/episodes", timeout=10)
    response.raise_for_status()
    path.write_text(response.text, encoding="utf-8")
    print(f"{position}/{len(shows)} {show['name']}")
    time.sleep(0.6)

print("Téléchargement terminé")