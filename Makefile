PYTHON = .venv/bin/python

.PHONY: help install db stop data search app evaluate

help:
	@echo "make install   installe les bibliothèques"
	@echo "make db        démarre la base"
	@echo "make stop      arrête la base (les données restent)"
	@echo "make data      télécharge, nettoie et charge les séries"
	@echo "make search    cherche dans le terminal"
	@echo "make app       ouvre l'interface"
	@echo "make evaluate  mesure la qualité de la recherche"

install:
	$(PYTHON) -m pip install -r requirements.txt

db:
	docker compose up -d

stop:
	docker compose stop

data: db
	$(PYTHON) -m plotseek.pipeline.extract_shows
	$(PYTHON) -m plotseek.pipeline.clean_shows
	$(PYTHON) -m plotseek.pipeline.load_shows

search: db
	$(PYTHON) -m plotseek.search

app: db
	$(PYTHON) -m streamlit run app.py

evaluate:
	$(PYTHON) -m plotseek.evaluation.evaluate
