import json
from pathlib import Path

from sentence_transformers import CrossEncoder, SentenceTransformer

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

model = SentenceTransformer("BAAI/bge-m3")
reranker = CrossEncoder("BAAI/bge-reranker-v2-m3")
show_vectors = model.encode([show["summary"] for show in shows], normalize_embeddings=True)


def find_rank(candidates, expected_id):
    ids = [show["id"] for show in candidates]
    if expected_id in ids:
        return ids.index(expected_id) + 1
    return "hors du top 20"


for question, expected_id in TESTS:
    # Étape 1 : la recherche rapide garde 20 candidates
    question_vector = model.encode(question, normalize_embeddings=True)
    best = (show_vectors @ question_vector).argsort()[::-1][:20]
    candidates = [shows[i] for i in best]

    # Étape 2 : le reranker relit chaque candidate avec la question
    pairs = [(question, show["summary"]) for show in candidates]
    order = reranker.predict(pairs).argsort()[::-1]
    reranked = [candidates[i] for i in order]

    print(question)
    print("  Avant :", find_rank(candidates, expected_id))
    print("  Après :", find_rank(reranked, expected_id))