#!/usr/bin/env python3
"""
Costruisce il sito statico (cartella ./site) da api_data.csv e home_template.html.
I dati vengono incorporati nella pagina: ricerca e grafici girano nel browser.

Uso locale:   python build_site.py     (poi apri site/index.html)
Su GitHub:    lo lancia il workflow .github/workflows/pubblica.yml a ogni aggiornamento del dataset.
"""
import datetime
import json
import pathlib
import sys

import pandas as pd

SITE = pathlib.Path("site")
DATI = pathlib.Path("api_data.csv")
TEMPLATE = pathlib.Path("home_template.html")
LISTE = pathlib.Path("liste_pubblicate.json")   # creato da prepara_liste.py (facoltativo)
COLL = pathlib.Path("collezione.json")          # creato da prepara_collezione.py (facoltativo)

# colonna del CSV -> chiave corta usata nella pagina
CAMPI = {"Title": "t", "Year": "y", "Duration": "d", "Country": "c", "Director": "di",
         "Writer": "w", "Actors": "a", "Genres": "g", "Rating": "r", "imdbRating": "i"}


def main():
    for f in (DATI, TEMPLATE):
        if not f.exists():
            sys.exit(f"Manca {f}: impossibile costruire il sito.")
    df = pd.read_csv(DATI, encoding="utf-8-sig")
    df = df.dropna(subset=["Title", "Year", "Rating"])[list(CAMPI)].rename(columns=CAMPI)
    film = json.loads(df.to_json(orient="records", force_ascii=False))   # NaN -> null

    dati = {"film": film,
            "agg": datetime.datetime.now(datetime.timezone.utc).strftime("%d/%m/%Y %H:%M UTC")}
    if COLL.exists():
        dati["coll"] = json.loads(COLL.read_text(encoding="utf-8"))
    if LISTE.exists():
        dati["liste"] = json.loads(LISTE.read_text(encoding="utf-8"))
    js = json.dumps(dati, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    SITE.mkdir(exist_ok=True)
    (SITE / "index.html").write_text(
        TEMPLATE.read_text(encoding="utf-8").replace("__DATI_JSON__", js), encoding="utf-8")
    (SITE / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Sito pronto in ./site ({len(film)} film)")


if __name__ == "__main__":
    main()
