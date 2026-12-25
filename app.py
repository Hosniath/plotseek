import streamlit as st

from plotseek.search import search

st.title("PlotSeek")
st.write("Décris une histoire, une scène ou une ambiance, et retrouve la série.")

question = st.text_input("Ta description")

if question.strip():
    with st.spinner("Recherche en cours..."):
        results = search(question)

    for rank, show in enumerate(results, start=1):
        poster, details = st.columns([1, 3])

        with poster:
            if show["image"]:
                st.image(show["image"])

        with details:
            st.subheader(f"{rank}. {show['name']}")
            st.caption(f"{', '.join(show['genres'])} · score {show['score']:.2f}")
            st.write(show["summary"])
            st.link_button("Voir sur TVmaze", show["url"])

st.caption("Données : [TVmaze](https://www.tvmaze.com), licence CC BY-SA 4.0")