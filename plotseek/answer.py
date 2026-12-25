import ollama

from plotseek.config import LLM_NAME

PROMPT = """Tu aides une personne à retrouver une série à partir de sa description.

Voici les résultats du moteur de recherche :

{context}

Description de la personne : {question}

Consignes :
- Utilise uniquement les résultats ci-dessus, jamais tes propres connaissances.
- Dis quel résultat correspond le mieux, et pourquoi, en 2 ou 3 phrases.
- Si plusieurs résultats peuvent convenir, cite-les.
- Si aucun ne correspond vraiment, dis-le clairement.
- Réponds en français."""


def build_context(results):
    blocks = []

    for rank, result in enumerate(results, start=1):
        title = result["name"]
        if "season" in result:
            title = f"{title}, saison {result['season']}, épisode {result['number']}"
        blocks.append(f"[{rank}] {title}\n{result['summary']}")

    return "\n\n".join(blocks)


def explain(question, results):
    prompt = PROMPT.format(context=build_context(results), question=question)
    stream = ollama.chat(
        model=LLM_NAME,
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": 0},
        think=False,
        stream=True,
    )

    for chunk in stream:
        yield chunk["message"]["content"]