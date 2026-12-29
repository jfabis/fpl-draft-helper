# FPL Draft Helper

Interaktywny dashboard do draftu Fantasy Premier League — ciemny motyw, prognozy punktów
na sezon, Draft Score (0–100), sortowalne statystyki, limity pozycji, rekomendacje.

## Jak uruchomić (online, na telefonie)

Aplikacja działa jako strona statyczna — otwórz **`index.html`** (na GitHub Pages pod
adresem `https://jfabis.github.io/fpl-draft-helper/`). Nie wymaga backendu ani internetu.

**Włączenie GitHub Pages:**
1. Wejdź w to repozytorium → **Settings** → **Pages**
2. *Source*: **Deploy from a branch**
3. *Branch*: **main** / folder **/ (root)** → **Save**
4. Po chwili: `https://jfabis.github.io/fpl-draft-helper/`

## Funkcje

- **Prognoza sezonu** — punkty na sezon (na podstawie `points_per_game` × oczekiwane mecze)
- **Draft Score** — 0–100, sortowalny ranking wartości draftowej
- **Statystyki** każdego gracza: cena, punkty, forma, xG, xA, ICT, xP, prognoza
- **Filtry**: pozycja, klub, status + wyszukiwarka
- **Działania**: „Wybierz" (do mojego składu) i „Zajęty" (ktoś inny wziął)
- **Mój skład** pogrupowany po pozycjach z limitami (GKP 2, DEF 5, MID 5, FWD 3)
- **Rekomendacje**: najlepszy wybór + TOP na każdą pozycję
- Stan zapisywany w `localStorage` (przetrwa odświeżenie)

## Aktualizacja danych

`index.html` zawiera migawkę danych FPL. Aby odświeżyć przed draftem:

```powershell
cd source
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt

# okno 1:
cd backend
uvicorn main:app --port 8000

# okno 2 (w source/):
venv\Scripts\python build_static.py   # podmienia ../index.html
```

Szczegóły wdrożenia: [DEPLOY.md](DEPLOY.md).
Źródła (backend FastAPI + frontend): folder [`source/`](source/).

## Struktura

```
index.html          aplikacja (samodzielna, hostowana na Pages)
DEPLOY.md           instrukcja wdrożenia
source/
├── backend/        FastAPI — dane FPL, prognozy, rekomendacje
├── frontend/       HTML/CSS/JS
└── build_static.py generator index.html
```
