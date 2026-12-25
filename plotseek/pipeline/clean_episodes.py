import json
from pathlib import Path

from plotseek.text import clean_text

OUTPUT = Path("data/processed/episodes.json")

shows = json.loads(Path("data/processed/shows.json").read_text(encoding="utf-8"))

clean_episodes = []
total = 0
covered_shows = 0

for show in shows:
    path = Path(f"data/raw/episodes/{show['id']}.json")
    episodes = json.loads(path.read_text(encoding="utf-8"))
    total = total + len(episodes)

    with_summary = [episode for episode in episodes if episode["summary"]]
    if with_summary:
        covered_shows = covered_shows + 1

    for episode in with_summary:
        clean_episodes.append({
            "id": episode["id"],
            "show_id": show["id"],
            "season": episode["season"],
            "number": episode["number"],
            "name": episode["name"],
            "url": episode["url"],
            "summary": clean_text(episode["summary"]),
        })

OUTPUT.write_text(json.dumps(clean_episodes, ensure_ascii=False, indent=2), encoding="utf-8")

print("Épisodes au total :", total)
print("Épisodes avec résumé :", len(clean_episodes))
print("Séries couvertes :", covered_shows, "sur", len(shows))