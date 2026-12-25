import json
from pathlib import Path

import psycopg
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer

from plotseek.config import DB_URL, MODEL_NAME

episodes = json.loads(Path("data/processed/episodes.json").read_text(encoding="utf-8"))

print("Calcul des vecteurs...")
model = SentenceTransformer(MODEL_NAME)
vectors = model.encode(
    [episode["summary"] for episode in episodes],
    normalize_embeddings=True,
    show_progress_bar=True,
)

with psycopg.connect(DB_URL) as conn:
    register_vector(conn)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS episodes (
            id        INTEGER PRIMARY KEY,
            show_id   INTEGER NOT NULL REFERENCES shows (id),
            season    INTEGER,
            number    INTEGER,
            name      TEXT NOT NULL,
            url       TEXT NOT NULL,
            summary   TEXT NOT NULL,
            embedding VECTOR(1024) NOT NULL
        )
    """)
    conn.execute("TRUNCATE episodes")

    for episode, vector in zip(episodes, vectors):
        conn.execute(
            "INSERT INTO episodes VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            (episode["id"], episode["show_id"], episode["season"], episode["number"],
             episode["name"], episode["url"], episode["summary"], vector),
        )

    total = conn.execute("SELECT count(*) FROM episodes").fetchone()[0]

print("Épisodes dans la base :", total)