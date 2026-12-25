import psycopg
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer

DB_URL = "postgresql://plotseek:plotseek@localhost:5433/plotseek"

model = SentenceTransformer("BAAI/bge-m3")
question = input("Décris ta série : ")
vector = model.encode(question, normalize_embeddings=True)

with psycopg.connect(DB_URL) as conn:
    register_vector(conn)
    rows = conn.execute(
        """
        SELECT name, 1 - (embedding <=> %s) AS score
        FROM shows
        ORDER BY embedding <=> %s
        LIMIT 5
        """,
        (vector, vector),
    ).fetchall()

for rank, (name, score) in enumerate(rows, start=1):
    print(f"{rank}. {name} ({score:.2f})")