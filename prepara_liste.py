#!/usr/bin/env python3
"""
Prepara le liste Letterboxd da pubblicare sul sito.

Legge cartella/lists/<nome>.csv, abbina i film a api_data.csv e scrive liste_pubblicate.json
(solo i film gia' presenti nel dataset, nell'ordine della lista). Il resto dell'export di
Letterboxd resta sul tuo computer: su GitHub va solo liste_pubblicate.json.

Uso:  python prepara_liste.py        (nel notebook:  %run prepara_liste.py)
"""
import csv
import json
import pathlib

import pandas as pd #type:ignore

CARTELLA = pathlib.Path("cartella") / "lists"
DATI = pathlib.Path("api_data.csv")
OUT = pathlib.Path("liste_pubblicate.json")

# Liste da pubblicare: nome del file senza .csv (l'ordine qui e' l'ordine nel sito)
DA_PUBBLICARE = [
    "all-time-favourites",
    "best-movie-for-each-year",
    "christopher-nolan",
    "coen-brothers",
    "david-lynch",
    "debuts",
    "italiani",
    "john-carpenter",
    "martin-scorsese",
    "matteo-garrone",
    "my-early-film-journey",
    "oriental",
    "paul-thomas-anderson",
    "quentin-tarantino",
    "satoshi-kon",
    "sci-fi",
    "sergio-leone",
    "star-wars",
    "superhereos",
    "tim-burton",
    "wes-anderson"
]

# (titolo su Letterboxd, anno) -> titolo nel tuo dataset, solo se sono diversi
ALIAS = {
    # ("Roman Summer", 2000): "Estate romana",
}


def leggi_lista(percorso):
    """(nome, descrizione, [(titolo, anno), ...]) nell'ordine della lista."""
    with open(percorso, encoding="utf-8-sig", newline="") as f:
        righe = list(csv.reader(f))
    nome, descr, film, modo = percorso.stem, "", [], None
    for r in righe:
        if r[:2] == ["Date", "Name"]:                  # intestazione dei metadati
            modo = "meta"
        elif r[:3] == ["Position", "Name", "Year"]:    # intestazione dei film
            modo = "film"
        elif modo == "meta" and len(r) > 1:
            nome, descr, modo = r[1], (r[4] if len(r) > 4 else "").strip(), None
        elif modo == "film" and len(r) > 2 and r[2].isdigit():
            film.append((r[1].strip(), int(r[2])))
    return nome, descr, film


def main():
    dataset = pd.read_csv(DATI, encoding="utf-8-sig")
    presenti = {(t, int(y)) for t, y in zip(dataset["Title"], dataset["Year"])}

    print("Liste disponibili (film nel dataset / film totali):")
    for p in sorted(CARTELLA.glob("*.csv")):
        if "DESKTOP-" in p.stem:                       # copie di conflitto di OneDrive
            continue
        film = leggi_lista(p)[2]
        ok = sum((ALIAS.get((t, y), t), y) in presenti for t, y in film)
        print(f"  {'✓' if ok == len(film) else ' '} {p.stem}: {ok}/{len(film)}")

    out = []
    print("\nListe pubblicate:")
    for nome_file in DA_PUBBLICARE:
        p = CARTELLA / f"{nome_file}.csv"
        if not p.exists():
            print(f"  non trovo {p}")
            continue
        nome, descr, film = leggi_lista(p)
        film = [(ALIAS.get((t, y), t), y) for t, y in film]
        trovati = [[t, y] for t, y in film if (t, y) in presenti]
        mancanti = [f"{t} ({y})" for t, y in film if (t, y) not in presenti]
        print(f"  {nome}: {len(trovati)}/{len(film)} film")
        if mancanti:
            print("    non nel dataset (se e' solo un titolo diverso, aggiungi un ALIAS):", "; ".join(mancanti))
        out.append({"id": nome_file, "n": nome, "d": descr, "film": trovati})

    OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"\nScritto {OUT} ({len(out)} liste)")


if __name__ == "__main__":
    main()
