import streamlit as st

from plotseek.search import search_episodes, search_shows
from plotseek.answer import explain
st.title("PlotSeek")
st.write("Décris une histoire, une scène ou une ambiance, et retrouve la série.")

mode = st.radio("Tu cherches", ["Une série", "Une scène"], horizontal=True)
question = st.text_input("Ta description")

if question.strip():
    with st.spinner("Recherche en cours..."):
        if mode == "Une série":
            results = search_shows(question)
        else:
            results = search_episodes(question)
    if st.button("Demander l'avis de l'IA"):
        st.write_stream(explain(question, results))
        
    for rank, result in enumerate(results, start=1):
        if mode == "Une série":
            detail = ", ".join(result["genres"])
        else:
            detail = f"Saison {result['season']}, épisode {result['number']}"

        poster, details = st.columns([1, 3])

        with poster:
            if result["image"]:
                st.image(result["image"])

        with details:
            st.subheader(f"{rank}. {result['name']}")
            st.caption(f"{detail} · score {result['score']:.2f}")
            st.write(result["summary"])
            st.link_button("Voir sur TVmaze", result["url"])

st.caption("Données : [TVmaze](https://www.tvmaze.com), licence CC BY-SA 4.0")