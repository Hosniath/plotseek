import json 
from pathlib import Path

LANGUAGES = ["Korean", "Chinese", "Japanese", "Thai", "Hindi", "Tamil", "Telugu"]

for language in LANGUAGES:
    total = 0

    for path in Path("data/raw").glob("*.json"):
        shows = json.loads(path.read_text(encoding="utf-8"))

        for show in shows:
            if show["language"] == language and show["type"] == "Scripted" and show["summary"]:
                total = total + 1

    print(f"Total shows in {language}: {total}")