import json
from pathlib import Path

import psycopg
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer

DB_URL = "postgresql://plotseek:plotseek@localhost:5433/plotseek"

shows = json.loads(Path("data/processed/shows.json").read_text(encoding="utf-8"))

print("Calcul des vecteurs...")
model = SentenceTransformer("BAAI/bge-m3")
vectors = model.encode([show["summary"] for show in shows], normalize_embeddings=True)

with psycopg.connect(DB_URL) as conn:
    conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
    register_vector(conn)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS shows (
            id        INTEGER PRIMARY KEY,
            name      TEXT NOT NULL,
            language  TEXT NOT NULL,
            genres    TEXT[] NOT NULL,
            url       TEXT NOT NULL,
            image     TEXT,
            summary   TEXT NOT NULL,
            embedding VECTOR(1024) NOT NULL
        )
    """)
    conn.execute("TRUNCATE shows")

    for show, vector in zip(shows, vectors):
        conn.execute(
            "INSERT INTO shows VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            (show["id"], show["name"], show["language"], show["genres"],
             show["url"], show["image"], show["summary"], vector),
        )

    total = conn.execute("SELECT count(*) FROM shows").fetchone()[0]

print("Séries dans la base :", total)