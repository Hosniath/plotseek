import json
from pathlib import Path

import streamlit as st
from sentence_transformers import SentenceTransformer

MODEL_NAME = "BAAI/bge-m3"


@st.cache_resource(show_spinner="Préparation du moteur...")
def load_engine():
    shows = json.loads(Path("data/processed/shows.json").read_text(encoding="utf-8"))
    model = SentenceTransformer(MODEL_NAME)
    vectors = model.encode([show["summary"] for show in shows], normalize_embeddings=True)
    return shows, model, vectors


st.title("PlotSeek")
st.write("Décris une histoire, une scène ou une ambiance, et retrouve la série.")

shows, model, vectors = load_engine()
question = st.text_input("Ta description")

if question.strip():
    question_vector = model.encode(question, normalize_embeddings=True)
    scores = vectors @ question_vector
    best = scores.argsort()[::-1][:5]

    for rank, i in enumerate(best, start=1):
        show = shows[i]
        poster, details = st.columns([1, 3])

        with poster:
            if show["image"]:
                st.image(show["image"])

        with details:
            st.subheader(f"{rank}. {show['name']}")
            st.caption(f"{', '.join(show['genres'])} · score {scores[i]:.2f}")
            st.write(show["summary"])
            st.link_button("Voir sur TVmaze", show["url"])

st.caption("Données : [TVmaze](https://www.tvmaze.com), licence CC BY-SA 4.0")