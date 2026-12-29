# Wdrożenie FPL Draft Helper (wersja statyczna)

Plik `index.html` w tym folderze jest **samodzielny** — zawiera cały kod, style i dane
691 graczy. Działa bez backendu, bez internetu, na telefonie i komputerze.

## Aktualizacja danych przed draftem

Dane to migawka z dnia budowania. Aby odświeżyć (np. w dniu draftu):

```
cd ..                      # do folderu piaskownica
venv\Scripts\Activate.ps1
cd backend
uvicorn main:app --port 8000          # w osobnym oknie
# w drugim oknie:
venv\Scripts\python build_static.py   # nadpisze deploy/index.html
```

Potem ponownie wgraj `deploy/index.html` na hosting (krok 2 poniżej).

---

## Opcja A — GitHub Pages (darmowe, stały adres)

1. Wejdź na https://github.com/new, utwórz repozytorium np. `fpl-draft` (Public).
2. Kliknij **Add file → Upload files**, wgraj plik `index.html` z tego folderu.
3. **Commit changes**.
4. **Settings → Pages** → *Source*: `Deploy from a branch`,
   *Branch*: `main` / `root` → **Save**.
5. Po ~1 minucie adres: `https://TWOJA-NAZWA.github.io/fpl-draft/`
6. Otwórz ten adres na telefonie. Dodaj do ekranu głównego jak aplikację.

## Opcja B — Netlify Drop (bez Git-a, ~30 sekund)

1. Wejdź na https://app.netlify.com/drop
2. Przeciągnij folder `deploy` (albo sam plik `index.html`) na stronę.
3. Dostajesz adres typu `https://random-name.netlify.app`.
4. Możesz zmienić nazwę w Site settings → zmień na np. `fpl-draft-moj`.

## Opcja C — Cloudflare Pages

1. https://pages.cloudflare.com → *Create a project* → *Direct Upload*.
2. Wgraj folder `deploy`.
3. Adres `https://projekt.pages.dev`.

---

## Uwagi

- Dane w `index.html` nie odświeżają się same — to migawka. Przed draftem uruchom
  `build_static.py` jeszcze raz i podmien plik na hostingu.
- Stan draftu (kto wybrany, skład) zapisuje się w `localStorage` przeglądarki —
  przetrwa odświeżenie, ale jest per-urządzenie i per-przeglądarka.
- Aby draft synchronizował się między telefonem a komputerem, potrzebny byłby
  backend online + baza — to większy projekt (np. backend na Render + front na Pages).
