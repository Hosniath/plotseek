import json
from pathlib import Path

from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

shows = json.loads(Path("data/processed/shows.json").read_text(encoding="utf-8"))

summaries = [show["summary"] for show in shows]

print("Préparation....")

model = SentenceTransformer(MODEL_NAME)
show_vectors = model.encode(summaries, normalize_embeddings= True) 

while True:
    question = input("\nDécris ta série (Entrée pour quitter) : ").strip()
    if not question:
        break

    question_vector = model.encode(question, normalize_embeddings=True)
    scores = show_vectors @ question_vector
    best = scores.argsort()[::-1][:5]

    for rank, i in enumerate(best, start=1):
        print(f"{rank}. {shows[i]['name']} ({shows[i]['language']}) - Score: {scores[i]:.4f}")