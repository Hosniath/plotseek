import json
from pathlib import Path

from sentence_transformers import SentenceTransformer

MODELS = [
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
    "BAAI/bge-m3",
]

# (description, identifiant TVmaze de la série attendue)
TESTS = [
    ("un homme moderne se retrouve dans le corps d'une reine", 51568),
    ("une employée va à un rendez-vous arrangé et tombe sur son patron", 59755),
    ("un chirurgien prétentieux devient un fantôme et possède un autre médecin", 59338),
    ("un avocat de la mafia italienne rentre en Corée et s'attaque à une grande entreprise", 52656),
    ("des familles riches prêtes à tout dans un immeuble de luxe", 50469),
    ("une femme harcelée au lycée se venge de ses bourreaux des années plus tard", 65502),
]

shows = json.loads(Path("data/processed/shows.json").read_text(encoding="utf-8"))
ids = [show["id"] for show in shows]
summaries = [show["summary"] for show in shows]

for model_name in MODELS:
    print("\nModèle :", model_name)
    model = SentenceTransformer(model_name)
    show_vectors = model.encode(summaries, normalize_embeddings=True)
    found = 0

    for question, expected_id in TESTS:
        if expected_id not in ids:
            print("  Absente des données :", expected_id)
            continue

        question_vector = model.encode(question, normalize_embeddings=True)
        ranking = (show_vectors @ question_vector).argsort()[::-1].tolist()

        position = ids.index(expected_id)
        rank = ranking.index(position) + 1
        if rank <= 5:
            found = found + 1

        print(f"  {shows[position]['name']} : rang {rank} sur {len(shows)}")

    print("  Top 5 :", found, "sur", len(TESTS))