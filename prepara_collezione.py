#!/usr/bin/env python3
"""
Prepara la collezione di home video (foglio Excel) per il sito -> collezione.json

Il file Excel resta sul tuo computer: su GitHub va solo collezione.json.
Uso:  uv run --with pandas --with openpyxl prepara_collezione.py
      (oppure, se pandas e openpyxl sono installati:  python prepara_collezione.py)
"""
import json
import pathlib
import re
import sys
from collections import Counter

import pandas as pd #type: ignore

EXCEL = pathlib.Path("Collezione_Film.xlsx")   # <-- nome del tuo file (o percorso completo)
FOGLIO = 0                                      # primo foglio (oppure il nome del foglio)
SCALA = 10                                      # scala della colonna Valutazione (10 = voti da 1 a 10)
OUT = pathlib.Path("collezione.json")

# ordine delle colonne nel foglio -> chiavi usate dal sito
CHIAVI = ["t", "di", "g", "y", "d", "c", "p", "f", "r"]   # Titolo, Regista, Genere, Anno, Durata, Colore, Paese, Formato, Valutazione


def trova(raw, etichetta):
    """(riga, colonna) della prima cella uguale a `etichetta`."""
    for r in range(len(raw)):
        for c in range(raw.shape[1]):
            if str(raw.iat[r, c]).strip() == etichetta:
                return r, c
    return None


def testo(x):
    return None if pd.isna(x) else (str(x).strip() or None)


def numero(x, intero=False):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return None if pd.isna(v) else (int(v) if intero else v)


def colore(x):
    x = testo(x)
    return "B/N" if x and re.fullmatch(r"b\s*[/\\]\s*n", x, re.I) else x      # "B\N" -> "B/N"


def formato(x):
    x = testo(x)
    if x and re.fullmatch(r"blu[\s._-]*ray", x, re.I):                          # "Blu.ray" -> "Blu-ray"
        return "Blu-ray"
    return "DVD" if x and x.lower() == "dvd" else x


def main():
    raw = pd.read_excel(EXCEL, sheet_name=FOGLIO, header=None)
    pos = trova(raw, "Colonna1") or trova(raw, "Titolo")     # la tabella parte sotto questa riga
    if not pos:
        sys.exit("Non trovo l'intestazione della tabella (Colonna1 o Titolo).")
    r0, c0 = pos
    righe = raw.iloc[r0 + 1:, c0:c0 + len(CHIAVI)]
    righe.columns = CHIAVI
    righe = righe.dropna(subset=["t"])

    film = [{"t": testo(r.t), "di": testo(r.di), "g": testo(r.g), "y": numero(r.y, True), "d": numero(r.d, True),
             "c": colore(r.c), "p": testo(r.p), "f": formato(r.f), "r": numero(r.r)} for r in righe.itertuples()]

    OUT.write_text(json.dumps({"scala": SCALA, "film": film}, ensure_ascii=False, separators=(",", ":")),
                   encoding="utf-8")
    print(f"Scritto {OUT}: {len(film)} film, {sum(f['r'] is not None for f in film)} con valutazione")
    print("Formati:", dict(Counter(f["f"] for f in film)))
    print("Colore:", dict(Counter(f["c"] for f in film)))
    print("Paesi:", dict(Counter(f["p"] for f in film)))
    print("(controlla che non ci siano varianti dello stesso valore, es. 'Blu ray' e 'Blu-ray')")


if __name__ == "__main__":
    main()
