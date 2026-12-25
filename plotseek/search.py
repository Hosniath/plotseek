from functools import lru_cache

import psycopg
from pgvector.psycopg import register_vector
from psycopg.rows import dict_row
from sentence_transformers import SentenceTransformer

from plotseek.config import DB_URL, MODEL_NAME

SHOWS_QUERY = """
    SELECT name, genres, url, image, summary,
           1 - (embedding <=> %(vector)s) AS score
    FROM shows
    ORDER BY embedding <=> %(vector)s
    LIMIT %(limit)s
"""

EPISODES_QUERY = """
    SELECT shows.name, shows.image, episodes.season, episodes.number,
           episodes.url, episodes.summary,
           1 - (episodes.embedding <=> %(vector)s) AS score
    FROM episodes
    JOIN shows ON shows.id = episodes.show_id
    ORDER BY episodes.embedding <=> %(vector)s
    LIMIT %(limit)s
"""


@lru_cache
def get_model():
    return SentenceTransformer(MODEL_NAME)


def run_query(query, question, limit):
    vector = get_model().encode(question, normalize_embeddings=True)

    with psycopg.connect(DB_URL, row_factory=dict_row) as conn:
        register_vector(conn)
        return conn.execute(query, {"vector": vector, "limit": limit}).fetchall()


def search_shows(question, limit=5):
    return run_query(SHOWS_QUERY, question, limit)


def search_episodes(question, limit=5):
    return run_query(EPISODES_QUERY, question, limit)


if __name__ == "__main__":
    question = input("Décris ta série ou ta scène : ")

    print("\nSéries")
    for show in search_shows(question):
        print(f"  {show['name']} ({show['score']:.2f})")

    print("\nÉpisodes")
    for episode in search_episodes(question):
        print(f"  {episode['name']}, S{episode['season']}E{episode['number']} ({episode['score']:.2f})")