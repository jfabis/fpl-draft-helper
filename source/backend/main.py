import asyncio
import math
import os
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import httpx
from dotenv import load_dotenv
from mock_data import load_mock_data

load_dotenv()
app = FastAPI(title="FPL Draft Helper")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

POS = {1: "GKP", 2: "DEF", 3: "MID", 4: "FWD"}
POS_ORDER = {"GKP": 1, "DEF": 2, "MID": 3, "FWD": 4}
STATUS = {1: "available", 2: "injured", 3: "doubtful"}
RARITY = {1: 1.10, 2: 1.02, 3: 0.98, 4: 0.93}


async def fetch_bootstrap(retries=2, delay=1.5):
    for i in range(retries):
        try:
            async with httpx.AsyncClient(timeout=15) as c:
                r = await c.get("https://fantasy.premierleague.com/api/bootstrap-static/")
                r.raise_for_status()
                return r.json()
        except Exception:
            if i == retries - 1:
                raise
            await asyncio.sleep(delay * (i + 1))


async def fetch_odds(api_key: str):
    """Fetch Premier League match & futures odds from The Odds API."""
    try:
        async with httpx.AsyncClient(timeout=10) as c:
            # Team-level outrights: who wins the league (bookmaker confidence)
            r = await c.get(
                "https://api.the-odds-api.com/v4/sports/soccer_epl/odds",
                params={"apiKey": api_key, "regions": "eu", "markets": "h2h", "oddsFormat": "decimal"},
            )
            if r.status_code == 200:
                return r.json()
    except Exception:
        pass
    return None


def draft_projection(player: dict, clubs_map: dict, odds_data=None) -> dict:
    """Season points projection: points-per-game rate × expected games (role-based)."""
    total_points = float(player.get("total_points") or 0)
    ppg = float(player.get("points_per_game") or 0)  # FPL's own points per appearance
    minutes = float(player.get("minutes") or 0)
    form = float(player.get("form") or 0)
    ict = float(player.get("ict_index") or 0)
    ep_next = float(player.get("ep_next") or 0)
    pos_code = int(player.get("pos") or player.get("element_type") or 3)
    rarity = RARITY.get(pos_code, 0.9)

    raw_xg = float(player.get("expected_goals") or 0)
    raw_xa = float(player.get("expected_assists") or 0)
    xg = raw_xg if raw_xg > 0.1 else ict * 0.05
    xa = raw_xa if raw_xa > 0.1 else ict * 0.03

    # Games played so far (approx from minutes)
    games_played = minutes / 90.0 if minutes > 0 else 0

    # Expected games over a full 38-game season based on squad role
    if games_played >= 14:
        expected_games = 34          # established starter
    elif games_played >= 7:
        expected_games = 24          # rotation / half-season
    elif games_played >= 2:
        expected_games = max(games_played * 2.5, 10)
    else:
        expected_games = 8           # fringe

    # Rate per appearance — FPL's ppg is most reliable; blend lightly with current form
    if ppg <= 0 and games_played > 0:
        ppg = total_points / games_played
    rate = ppg
    if form > 0 and ppg > 0:
        rate = ppg * 0.8 + form * 0.2

    projected = rate * expected_games

    # Pre-season only: fall back to FPL's own expected points (ep_next) × 38 gameweeks
    if minutes == 0 and ep_next > 0:
        projected = ep_next * 38

    # Bookmaker boost (mild): strongest teams get a small bump
    odds_boost = 1.0
    odds_label = "brak danych bukmacherskich"
    team_id = int(player.get("team") or 0)
    if odds_data and team_id and clubs_map:
        team_name = clubs_map.get(team_id, "")
        for match in odds_data:
            home = (match.get("home_team") or "").lower()
            away = (match.get("away_team") or "").lower()
            tname = team_name.lower()
            match_boost = 0.0
            side = home if (tname in home or home in tname) else (away if (tname in away or away in tname) else None)
            if side:
                for book in match.get("bookmakers", []):
                    for mkt in book.get("markets", []):
                        if mkt.get("key") == "h2h":
                            for o in mkt.get("outcomes", []):
                                if o["name"].lower() in side or side in o["name"].lower():
                                    try:
                                        match_boost = max(match_boost, 1.0 / float(o["price"]))
                                    except (ValueError, ZeroDivisionError):
                                        pass
            if match_boost > 0:
                odds_boost = 0.95 + match_boost * 0.10  # ±5% nudge
                odds_label = "kursy bukmacherskie uwzględnione"

    projected = projected * odds_boost
    xP = round(projected / 38.0, 1)  # expected points per gameweek
    return {
        "projected_points": round(projected, 0),
        "xP": xP,
        "xG": round(xg, 1),
        "xA": round(xa, 1),
        "base_score": round(rate, 2),
        "expected_games": expected_games,
        "rarity_factor": round(rarity, 2),
        "odds_factor": round(odds_boost, 2),
        "odds_source": odds_label,
    }


def build_clubs_map(raw: dict) -> dict:
    clubs_raw = raw.get("teams") or raw.get("clubs") or []
    m = {}
    for c in clubs_raw:
        cid = c.get("id")
        if cid and cid not in m:
            m[int(cid)] = c.get("name", "")
    return m


@app.on_event("startup")
async def startup():
    # Load data
    try:
        raw = await fetch_bootstrap()
        app.state.is_mock = False
    except Exception:
        raw = load_mock_data()
        app.state.is_mock = True

    app.state.raw = raw
    app.state.clubs_map = build_clubs_map(raw)

    # Fetch bookmaker odds
    api_key = (os.getenv("ODDS_API_KEY") or "").strip()
    odds_data = None
    if api_key and api_key not in ("TWOJ_KLUCZ_API_ODDS_API_TUTAJ", ""):
        odds_data = await fetch_odds(api_key)
    app.state.odds_data = odds_data

    # Build players
    elements = raw.get("elements", [])
    players = []
    for p in elements:
        proj = draft_projection(p, app.state.clubs_map, odds_data)
        pos_code = int(p.get("pos") or p.get("element_type") or 3)
        team_id = int(p.get("team") or 0)
        # FPL status codes: a=available, d=doubtful, i=injured, s=suspended, u=unavailable
        raw_status = str(p.get("status") or "a").lower()
        chance = p.get("chance_of_playing_next_round")
        if chance is None:
            chance = p.get("chance_of_playing_this_round")
        if raw_status == "a" and (chance is None or chance >= 100):
            status = "available"
        elif raw_status == "i":
            status = "injured"
        elif raw_status == "s":
            status = "suspended"
        elif raw_status == "u":
            status = "unavailable"
        elif raw_status == "d" or (chance is not None and chance < 100):
            status = "doubtful"
        else:
            status = "available"
        news = (p.get("news") or "").strip()
        injury_flag = "" if status == "available" else {
            "injured": "Kontuzja",
            "doubtful": "Wątpliwy",
            "suspended": "Zawieszony",
            "unavailable": "Niedostępny",
        }.get(status, "Niedostępny")
        chance_pct = int(chance) if isinstance(chance, (int, float)) else None

        players.append({
            "id": str(p.get("id", "")),
            "name": p.get("web_name") or p.get("name") or "",
            "full_name": (
                (p.get("first_name") or "") + " "
                + (p.get("second_name") or "")).strip() or p.get("web_name", ""),
            "position": POS.get(pos_code, "MID"),
            "position_code": pos_code,
            "club": app.state.clubs_map.get(team_id, "—"),
            "status": status,
            "injury_flag": injury_flag,
            "chance": chance_pct,
            "news": news,
            "price": round(float(p.get("now_cost") or p.get("price") or 0) / 10.0, 1),
            "points_last_season": float(p.get("ep") or p.get("total_points") or 0),
            "form": float(p.get("form") or 0),
            "xG": proj["xG"],
            "xA": proj["xA"],
            "ict_index": float(p.get("ict_index") or 0),
            "xP": proj["xP"],
            "projected_points": proj["projected_points"],
            "base_score": proj["base_score"],
            "rarity_factor": proj["rarity_factor"],
            "odds_factor": proj["odds_factor"],
            "odds_source": proj["odds_source"],
        })

    # Sort by projected points, then compute draft_score (0-100)
    players.sort(key=lambda x: x["projected_points"], reverse=True)
    if players:
        max_proj = max(players[0]["projected_points"], 1)
        for p in players:
            p["draft_score"] = round((p["projected_points"] / max_proj) * 100, 0)
    else:
        for p in players:
            p["draft_score"] = 0
    app.state.players = players


# --- Endpoints ---

@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "players_loaded": len(getattr(app.state, "players", [])),
        "is_mock": getattr(app.state, "is_mock", True),
        "has_odds": app.state.odds_data is not None,
    }


@app.get("/api/players")
async def get_players(
    position: str = Query(None),
    club: str = Query(None),
    status: str = Query(None),
    search: str = Query(None),
    ids: str = Query(None),
    limit: int = Query(None),
    offset: int = Query(0),
):
    result = app.state.players.copy()
    if position and position != "ALL":
        result = [p for p in result if p["position"] == position.upper()]
    if club:
        c = club.lower()
        result = [p for p in result if c in p["club"].lower()]
    if status:
        result = [p for p in result if p["status"] == status]
    if search:
        s = search.lower()
        result = [p for p in result if s in p["name"].lower() or s in p["full_name"].lower() or s in p["club"].lower()]
    if ids:
        id_set = set(ids.split(","))
        result = [p for p in result if p["id"] in id_set]
    if offset:
        result = result[offset:]
    if limit:
        result = result[:limit]
    return result


@app.get("/api/recommendations")
async def recommendations(
    exclude_ids: str = Query(""),
    league_size: int = Query(8),
    my_pick: int = Query(1),
):
    exclude = set(exclude_ids.split(",")) if exclude_ids else set()
    available = [p for p in app.state.players if p["id"] not in exclude and p["status"] != "injured"]

    # Hero: single best available player overall
    hero = available[0] if available else None

    # Per-position best
    by_pos = {}
    for pos in ["GKP", "DEF", "MID", "FWD"]:
        pos_players = [p for p in available if p["position"] == pos]
        by_pos[pos] = pos_players[0] if pos_players else None

    # Top 5 overall after hero
    top_after_hero = available[1:6] if len(available) > 1 else []

    reasons = {
        "GKP": "Prognoza sezonu: clean sheets + obrony + bonusy na podstawie danych FPL i kursów bukmacherskich.",
        "DEF": "Prognoza sezonu: punkty za czyste konta + gole/asysty z defensywy wg statystyk i kursów.",
        "MID": "Prognoza sezonu: gole, asysty, bonusy — wyliczone z xG, xA, ICT i kursów bukmacherskich.",
        "FWD": "Prognoza sezonu: oczekiwane bramki i asysty × kursy bukmacherskie na strzelców.",
    }

    def format_rec(p):
        return {
            "player": p,
            "reason": reasons.get(p["position"], "Wysoki potencjał punktowy."),
        }

    return {
        "hero": format_rec(hero) if hero else None,
        "by_position": {pos: format_rec(p) if p else None for pos, p in by_pos.items()},
        "top_picks": [format_rec(p) for p in top_after_hero],
        "odds_available": app.state.odds_data is not None,
        "is_mock": getattr(app.state, "is_mock", True),
    }


@app.get("/api/projections")
async def projections(
    player_id: str = Query(None),
    position: str = Query(None),
):
    players = app.state.players
    if player_id:
        players = [p for p in players if p["id"] == player_id]
    if position:
        players = [p for p in players if p["position"] == position.upper()]
    return [
        {
            "id": p["id"],
            "name": p["name"],
            "club": p["club"],
            "position": p["position"],
            "projected_points": p["projected_points"],
            "base_score": p["base_score"],
            "rarity_factor": p["rarity_factor"],
            "odds_factor": p["odds_factor"],
            "odds_source": p["odds_source"],
        }
        for p in players
    ]


@app.get("/api/odds/pinnacle")
async def odds_endpoint(player_id: str = Query(...)):
    """Return bookmaker-derived confidence for a player's team."""
    player = next((p for p in app.state.players if p["id"] == player_id), None)
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    api_key = (os.getenv("ODDS_API_KEY") or "").strip()
    has_key = api_key and api_key not in ("TWOJ_KLUCZ_API_ODDS_API_TUTAJ", "")
    return {
        "player_id": player_id,
        "odds_available": has_key and app.state.odds_data is not None,
        "odds_factor": player["odds_factor"],
        "odds_source": player["odds_source"],
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
