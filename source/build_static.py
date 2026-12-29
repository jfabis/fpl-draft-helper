"""Generuje samodzielny index.html (FPL Draft Helper) z danymi wbudowanymi.

Uzycie:
  1. Uruchom backend:  venv/Scripts/uvicorn main:app --port 8000   (w folderze backend/)
  2. Uruchom:          venv/Scripts/python build_static.py
  3. Wynik:            deploy/index.html  <- ten plik hostujesz (GitHub Pages / Netlify)

Plik deploy/index.html jest samodzielny: dziala bez backendu, bez internetu,
na telefonie, z kazdego serwera statycznego.
"""
import json
import os
import re
import datetime
import urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
DEPLOY = os.path.join(BASE, "deploy")
os.makedirs(DEPLOY, exist_ok=True)

# 1. Pobierz przetworzone dane z dzialajacego backendu (albo z cache)
CACHE = os.path.join(BASE, "players_cache.json")
try:
    print("Pobieram dane z backendu (127.0.0.1:8000)...")
    data = json.loads(urllib.request.urlopen("http://127.0.0.1:8000/api/players", timeout=15).read())
    with open(CACHE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
except Exception as e:
    print(f"  Backend niedostepny ({e}); uzywam players_cache.json")
    data = json.load(open(CACHE, encoding="utf-8"))
print(f"  {len(data)} graczy")

# 2. Wczytaj zrodla frontendu
html = open(os.path.join(BASE, "frontend", "index.html"), encoding="utf-8").read()
css = open(os.path.join(BASE, "frontend", "style.css"), encoding="utf-8").read()
app = open(os.path.join(BASE, "frontend", "app.js"), encoding="utf-8").read()

# 3. Podmien warstwe sieciowa na dane wbudowane
old_init = """  // --- Init ---
  function init() {
    loadState();
    apiFetch('/api/health', 3000)
      .then(function () {
        backendOk = true;
        return apiFetch('/api/players', 8000);
      })
      .then(function (list) {
        players = list;
        updateBackendStatus(true);
        populateClubFilter();
        return refreshRecommendations();
      })
      .then(function () { renderAll(); })
      .catch(function () {
        backendOk = false;
        updateBackendStatus(false);
        renderAll();
      });
  }"""
new_init = """  // --- Init (static: data embedded) ---
  function init() {
    loadState();
    players = window.__FPL_DATA__ || [];
    updateBackendStatus(true);
    populateClubFilter();
    refreshRecommendations();
    renderAll();
  }"""
assert old_init in app, "Blok init() nie znaleziony — frontend/app.js zmieniony?"
app = app.replace(old_init, new_init)

old_rec = """  // --- Recommendations ---
  function refreshRecommendations() {
    var exclude = Object.keys(pickedIds()).join(',');
    return apiFetch('/api/recommendations?exclude_ids=' + encodeURIComponent(exclude), 5000)
      .then(function (data) {
        updateHero(data.hero);
        updatePositions(data.by_position);
      }).catch(function () { updateHero(null); updatePositions(null); });
  }"""
new_rec = """  // --- Recommendations (computed locally) ---
  var REASONS = {
    GKP: 'Prognoza sezonu: clean sheets + obrony + bonusy (dane FPL).',
    DEF: 'Prognoza sezonu: czyste konta + gole/asysty z defensywy (dane FPL).',
    MID: 'Prognoza sezonu: gole, asysty, bonusy z xG/xA i ICT.',
    FWD: 'Prognoza sezonu: oczekiwane bramki i asysty z danych FPL.'
  };
  function refreshRecommendations() {
    var taken = pickedIds();
    var avail = players.filter(function (p) { return !taken[p.id] && p.status !== 'injured'; });
    var hero = avail[0] || null;
    var byPosRec = {};
    POSITIONS.forEach(function (pos) {
      var pl = avail.find(function (p) { return p.position === pos; }) || null;
      byPosRec[pos] = pl ? { player: pl, reason: REASONS[pos] } : null;
    });
    updateHero(hero ? { player: hero, reason: REASONS[hero.position] || '' } : null);
    updatePositions(byPosRec);
  }"""
assert old_rec in app, "Blok refreshRecommendations() nie znaleziony"
app = app.replace(old_rec, new_rec)

old_status = """  function updateBackendStatus(ok) {
    document.getElementById('bdot').className = 'badge ' + (ok ? 'live' : 'off');
    document.getElementById('bmsg').textContent = ok ? 'OK · ' + players.length + ' graczy' : 'Offline';
  }"""
new_status = """  function updateBackendStatus(ok) {
    document.getElementById('bdot').className = 'badge ' + (ok ? 'live' : 'off');
    document.getElementById('bmsg').innerHTML = players.length + ' graczy<span class="date-suffix"> · dane z __DATA_DATE__</span>';
  }"""
assert old_status in app, "Blok updateBackendStatus() nie znaleziony"
app = app.replace(old_status, new_status)
app = app.replace("__DATA_DATE__", datetime.date.today().isoformat())

app = app.replace(
    "refreshRecommendations().then(function () { renderAll(); }).catch(function () {});",
    "refreshRecommendations(); renderAll();"
)

# 4. Zloz jeden plik
body = re.search(r"<body>(.*)</body>", html, re.DOTALL).group(1)
single = f"""<!DOCTYPE html>
<html lang="pl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>FPL Draft Helper</title>
<style>
{css}
</style>
</head>
<body>
{body}
<script>window.__FPL_DATA__ = {json.dumps(data, ensure_ascii=False)};</script>
<script>
{app}
</script>
</body>
</html>"""

out = os.path.join(DEPLOY, "index.html")
open(out, "w", encoding="utf-8").write(single)
print(f"Gotowe: {out}  ({os.path.getsize(out)//1024} KB)")
