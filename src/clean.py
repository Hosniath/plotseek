import html
import json
import re
from pathlib import Path

LANGUAGES = ["Korean"]
OUTPUT = Path("data/processed/shows.json")


def clean_text(text):
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    return " ".join(text.split())


clean_shows = []

for path in sorted(Path("data/raw").glob("*.json")):
    shows = json.loads(path.read_text(encoding="utf-8"))

    for show in shows:
        if show["language"] in LANGUAGES and show["type"] == "Scripted" and show["summary"]:
            clean_shows.append({
                "id": show["id"],
                "name": show["name"],
                "language": show["language"],
                "genres": show["genres"],
                "url": show["url"],
                "image": show["image"]["medium"] if show["image"] else None,
                "summary": clean_text(show["summary"]),
            })

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.write_text(json.dumps(clean_shows, ensure_ascii=False, indent=2), encoding="utf-8")

print("Séries enregistrées :", len(clean_shows))

for show in clean_shows:
    if show["name"] == "Mr. Queen":
        print(show["summary"])