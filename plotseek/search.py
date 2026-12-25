from functools import lru_cache

import psycopg
from pgvector.psycopg import register_vector
from psycopg.rows import dict_row
from sentence_transformers import SentenceTransformer

from plotseek.config import DB_URL, MODEL_NAME


@lru_cache
def get_model():
    return SentenceTransformer(MODEL_NAME)


def search(question, limit=5):
    vector = get_model().encode(question, normalize_embeddings=True)

    with psycopg.connect(DB_URL, row_factory=dict_row) as conn:
        register_vector(conn)
        return conn.execute(
            """
            SELECT name, genres, url, image, summary,
                   1 - (embedding <=> %s) AS score
            FROM shows
            ORDER BY embedding <=> %s
            LIMIT %s
            """,
            (vector, vector, limit),
        ).fetchall()


if __name__ == "__main__":
    question = input("Décris ta série : ")
    for rank, show in enumerate(search(question), start=1):
        print(f"{rank}. {show['name']} ({show['score']:.2f})")