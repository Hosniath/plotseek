# PlotSeek

> 🚧 Projet en cours de développement

**Décris une histoire, une scène ou une ambiance, et retrouve la série.**

PlotSeek retrouve un K-drama dont on a oublié le titre, à partir d'une phrase écrite en français. Un modèle de langage lit ensuite les résultats et explique lequel correspond le mieux.

Exemple : « il l'emmène à la mer en faisant croire à un voyage de travail » → *Business Proposal*, saison 1, épisode 6.

## Ce que fait l'application

- **Chercher une série** à partir de son histoire.
- **Chercher une scène** et retrouver l'épisode.
- **Demander l'avis de l'IA**, qui choisit parmi les résultats et explique pourquoi, ou dit que rien ne correspond.

Tout tourne en local, sans clé d'API.

## Comment ça marche

```mermaid
flowchart LR
    A[API TVmaze] -->|extract| B[JSON bruts]
    B -->|clean| C[JSON propres]
    C -->|load + bge-m3| D[(PostgreSQL + pgvector)]
    Q[Description] -->|bge-m3| D
    D -->|5 résultats| E[Gemma 4 via Ollama]
    E --> F[Réponse expliquée]
```

1. **Extract** : télécharge les séries et les épisodes depuis TVmaze, et garde une copie brute.
2. **Clean** : garde les fictions coréennes qui ont un résumé, et retire les balises HTML.
3. **Load** : transforme chaque résumé en vecteur, puis enregistre le tout dans PostgreSQL.
4. **Recherche** : transforme la description en vecteur et trouve les résumés les plus proches.
5. **Réponse** : le modèle de langage reçoit les 5 résultats et rédige une explication à partir de ces textes.

## Technologies

| Besoin | Outil |
|---|---|
| Données | API TVmaze |
| Vecteurs (embeddings) | `BAAI/bge-m3` avec sentence-transformers |
| Base de données | PostgreSQL et pgvector, dans Docker |
| Modèle de langage | `gemma4:12b` avec Ollama |
| Interface | Streamlit |

## Données

| | Nombre |
|---|---|
| Séries coréennes | 450 |
| Épisodes avec résumé | 2 176 sur 8 319 |
| Séries avec au moins un épisode résumé | 168 sur 450 |

## Choix techniques et mesures

**Pourquoi bge-m3 ?** Les résumés sont en anglais et les questions en français, il fallait donc un modèle multilingue. J'en ai comparé deux sur 240 séries, en regardant la place de la bonne série :

| Série attendue | MiniLM multilingue | bge-m3 |
|---|---|---|
| Mr. Queen | 3 | **1** |
| Business Proposal | 12 | **1** |
| Ghost Doctor | 1 | 1 |
| Vincenzo | 1 | 1 |
| The Penthouse | 18 | **3** |
| **Dans le top 5** | 3 sur 5 | **5 sur 5** |

**Pourquoi pas de reranker ?** J'ai testé `BAAI/bge-reranker-v2-m3` sur 6 descriptions, avec un catalogue élargi. Le résultat est mitigé :

| | Sans reranker | Avec reranker |
|---|---|---|
| Dans le top 5 | 5 sur 6 | **6 sur 6** |
| À la 1re place | **4 sur 6** | 3 sur 6 |

Il rend aussi la recherche plus lente. Je referai ce test avec plus de descriptions avant de décider.

**Pourquoi pgvector ?** Les vecteurs, les séries et les épisodes sont dans la même base. Une seule requête SQL suffit pour chercher par le sens et relier un épisode à sa série.

## Installation

Il faut Python, Docker et [Ollama](https://ollama.com). Le projet est développé sur un Mac avec 24 Go de mémoire. Les modèles demandent environ 10 Go d'espace disque.

```bash
python3 -m venv .venv
make install
ollama pull gemma4:12b
make data
make app
```

`make data` peut prendre plusieurs minutes la première fois, car le script fait des pauses pour respecter la limite de requêtes de TVmaze.

| Commande | Rôle |
|---|---|
| `make data` | Télécharge, nettoie et charge les données |
| `make app` | Ouvre l'interface |
| `make search` | Cherche dans le terminal |
| `make evaluate` | Mesure la qualité de la recherche |
| `make stop` | Arrête la base sans perdre les données |

## Limites

- Le catalogue ne contient qu'une partie des séries coréennes de TVmaze.
- Seuls 26 % des épisodes ont un résumé : beaucoup de scènes sont introuvables.
- Les épisodes d'une même série se ressemblent, donc le bon épisode ne sort pas toujours en premier.
- L'évaluation repose sur 6 descriptions seulement, écrites en connaissant les résumés.
- Le modèle de langage peut se tromper. Les résumés restent affichés pour vérifier.

## Prochaines étapes

- [ ] Évaluer sur une vingtaine de descriptions
- [ ] Compléter les résumés manquants avec Wikipédia
- [ ] Ajouter des tests automatiques avec GitHub Actions
- [ ] Ajouter d'autres pays d'Asie
- [ ] Mettre l'application en ligne

## Crédits

Data provided by [TVmaze](https://www.tvmaze.com), licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
