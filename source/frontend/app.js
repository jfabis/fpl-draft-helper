(function () {
  'use strict';

  const API = 'http://127.0.0.1:8000';
  const STORE = 'fpldraft:v3';
  const POSITIONS = ['GKP', 'DEF', 'MID', 'FWD'];
  const SQUAD_LIMITS = { GKP: 2, DEF: 5, MID: 5, FWD: 3 };
  const POS_LABEL = { GKP: 'Bramkarze', DEF: 'Obrońcy', MID: 'Pomocnicy', FWD: 'Napastnicy' };
  const COLUMNS = [
    { key: 'name', label: 'Zawodnik', numeric: false },
    { key: 'position', label: 'Poz', numeric: false },
    { key: 'price', label: '£', numeric: true },
    { key: 'points_last_season', label: 'Punkty', numeric: true },
    { key: 'form', label: 'Forma', numeric: true },
    { key: 'xG', label: 'xG', numeric: true },
    { key: 'xA', label: 'xA', numeric: true },
    { key: 'ict_index', label: 'ICT', numeric: true },
    { key: 'xP', label: 'xP', numeric: true },
    { key: 'projected_points', label: 'Proj.', numeric: true },
    { key: 'draft_score', label: 'DS', numeric: true },
  ];

  // state.picks = [{ playerId, mine: true/false }]
  var state = { picks: [] };
  var players = [];
  var sortCol = 'draft_score';
  var sortDir = -1;
  window.heroPlayerId = null;
  window.posPlayerIds = { GKP: null, DEF: null, MID: null, FWD: null };
  var backendOk = false;

  // --- Helpers ---
  function pickedIds() {
    var s = {};
    state.picks.forEach(function (x) { s[x.playerId] = true; });
    return s;
  }
  function myPicks() {
    return state.picks.filter(function (x) { return x.mine; });
  }
  function myPicksByPos() {
    var m = { GKP: 0, DEF: 0, MID: 0, FWD: 0 };
    myPicks().forEach(function (pk) {
      var p = players.find(function (x) { return x.id === pk.playerId; });
      if (p && m[p.position] !== undefined) m[p.position]++;
    });
    return m;
  }
  function initials(name) {
    return (name || '??').split(/\s+/).map(function (w) { return w[0]; }).slice(0, 2).join('').toUpperCase();
  }
  function esc(s) { var d = document.createElement('div'); d.textContent = s || ''; return d.innerHTML; }

  // --- Persistence ---
  function loadState() {
    try {
      var raw = localStorage.getItem(STORE);
      if (raw) state = Object.assign({ picks: [] }, JSON.parse(raw));
    } catch (e) { state.picks = []; }
    if (!Array.isArray(state.picks)) state.picks = [];
  }
  function saveState() { localStorage.setItem(STORE, JSON.stringify(state)); }

  // --- API ---
  function apiFetch(path, ms) {
    var ctrl = new AbortController();
    var t = setTimeout(function () { ctrl.abort(); }, ms || 5000);
    return fetch(API + path, { signal: ctrl.signal })
      .then(function (r) { if (!r.ok) throw Error('HTTP ' + r.status); return r.json(); })
      .finally(function () { clearTimeout(t); });
  }

  // --- Init ---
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
  }

  function updateBackendStatus(ok) {
    document.getElementById('bdot').className = 'badge ' + (ok ? 'live' : 'off');
    document.getElementById('bmsg').textContent = ok ? 'OK · ' + players.length + ' graczy' : 'Offline';
  }

  function populateClubFilter() {
    var clubs = [];
    players.forEach(function (p) { if (clubs.indexOf(p.club) === -1) clubs.push(p.club); });
    clubs.sort();
    var sel = document.getElementById('filter-club');
    var prev = sel.value;
    sel.innerHTML = '<option value="">Klub</option>';
    clubs.forEach(function (c) {
      var o = document.createElement('option'); o.value = c; o.textContent = c; sel.appendChild(o);
    });
    if (clubs.indexOf(prev) !== -1) sel.value = prev;
  }

  // --- Recommendations ---
  function refreshRecommendations() {
    var exclude = Object.keys(pickedIds()).join(',');
    return apiFetch('/api/recommendations?exclude_ids=' + encodeURIComponent(exclude), 5000)
      .then(function (data) {
        updateHero(data.hero);
        updatePositions(data.by_position);
      }).catch(function () { updateHero(null); updatePositions(null); });
  }

  function updateHero(rec) {
    var btn = document.getElementById('hero-pick-btn');
    var initEl = document.getElementById('hero-initials');
    if (!rec || !rec.player) {
      document.getElementById('hero-name').textContent = 'Brak rekomendacji';
      document.getElementById('hero-proj').textContent = '—';
      initEl.textContent = '??';
      document.getElementById('hero-meta').innerHTML = '';
      document.getElementById('hero-stats').innerHTML = '';
      document.getElementById('hero-reason').textContent = '';
      btn.textContent = '—'; btn.disabled = true;
      window.heroPlayerId = null; return;
    }
    var p = rec.player;
    window.heroPlayerId = p.id;
    initEl.textContent = initials(p.name);
    document.getElementById('hero-name').textContent = p.name;
    document.getElementById('hero-meta').innerHTML =
      esc(p.position) + ' &middot; ' + esc(p.club) + ' &middot; £' + p.price.toFixed(1) + 'm';
    document.getElementById('hero-stats').innerHTML =
      '<span class="stat-pill">Forma <strong>' + (p.form || 0).toFixed(1) + '</strong></span>' +
      '<span class="stat-pill">xG <strong>' + (p.xG || 0).toFixed(1) + '</strong></span>' +
      '<span class="stat-pill">xA <strong>' + (p.xA || 0).toFixed(1) + '</strong></span>' +
      '<span class="stat-pill">ICT <strong>' + (p.ict_index || 0).toFixed(0) + '</strong></span>' +
      '<span class="stat-pill">xP <strong>' + (p.xP || 0).toFixed(1) + '</strong></span>' +
      '<span class="stat-pill">DS <strong>' + (p.draft_score || 0) + '</strong></span>';
    document.getElementById('hero-proj').textContent = Math.round(p.projected_points || 0);
    document.getElementById('hero-reason').textContent = rec.reason || '';

    var taken = pickedIds()[p.id];
    btn.onclick = function () { takePlayer(p.id, true); };
    if (taken) {
      btn.textContent = 'Zajęty'; btn.disabled = true;
      btn.className = 'btn sm hero-pick-btn';
    } else {
      btn.textContent = 'Wybierz'; btn.disabled = false;
      btn.className = 'btn primary hero-pick-btn';
    }
  }

  function updatePositions(byPos) {
    POSITIONS.forEach(function (pos) {
      var el = document.getElementById({ GKP: 'pos-gkp', DEF: 'pos-def', MID: 'pos-mid', FWD: 'pos-fwd' }[pos]);
      var nameEl = el.querySelector('.pos-name');
      var statEl = el.querySelector('.pos-stat');
      var btnEl = el.querySelector('.pos-pick-btn');
      var rec = byPos && byPos[pos];
      if (rec && rec.player) {
        var p = rec.player;
        window.posPlayerIds[pos] = p.id;
        nameEl.textContent = p.name;
        statEl.textContent = '£' + p.price.toFixed(1) + 'm · DS ' + (p.draft_score || 0);
        btnEl.textContent = 'Wybierz'; btnEl.disabled = false;
        btnEl.onclick = (function (pid) { return function () { takePlayer(pid, true); }; })(p.id);
      } else {
        window.posPlayerIds[pos] = null;
        nameEl.textContent = '—'; statEl.textContent = '';
        btnEl.textContent = 'Wybierz'; btnEl.disabled = true;
      }
    });
  }

  // --- Actions ---
  function takePlayer(playerId, mine) {
    if (pickedIds()[playerId]) return;
    if (mine) {
      var p = players.find(function (x) { return x.id === playerId; });
      if (p) {
        var counts = myPicksByPos();
        if (counts[p.position] >= SQUAD_LIMITS[p.position]) {
          var el = document.getElementById('squad-limit-msg');
          var names = { GKP: 'bramkarzy', DEF: 'obrońców', MID: 'pomocników', FWD: 'napastników' };
          el.textContent = 'Limit! Maks. ' + SQUAD_LIMITS[p.position] + ' ' + (names[p.position] || p.position) + '.';
          el.className = 'squad-limit-msg show';
          setTimeout(function () { el.className = 'squad-limit-msg'; }, 2500);
          return;
        }
      }
    }
    state.picks.push({ playerId: playerId, mine: !!mine });
    saveState();
    renderAll();
    refreshRecommendations().then(function () { renderAll(); }).catch(function () {});
  }
  window.takePlayer = takePlayer;

  function markTaken(playerId) { takePlayer(playerId, false); }
  window.markTaken = markTaken;

  function undoLast() {
    if (!state.picks.length) return;
    state.picks.pop();
    saveState();
    renderAll();
    refreshRecommendations().then(function () { renderAll(); }).catch(function () {});
  }

  function resetDraft() {
    if (!confirm('Zresetować cały draft?')) return;
    state.picks = [];
    saveState();
    renderAll();
    refreshRecommendations().then(function () { renderAll(); }).catch(function () {});
  }

  document.getElementById('undo-btn').addEventListener('click', undoLast);
  document.getElementById('reset-btn').addEventListener('click', resetDraft);

  // --- Color coding ---
  function scoreColor(ds) {
    if (ds >= 80) return 'rgba(2,249,120,0.12)';
    if (ds >= 60) return 'rgba(2,249,120,0.06)';
    if (ds >= 40) return 'transparent';
    if (ds >= 20) return 'rgba(242,78,94,0.04)';
    return 'rgba(242,78,94,0.07)';
  }
  function scoreTextColor(ds) {
    if (ds >= 80) return 'var(--accent)';
    if (ds >= 60) return '#5ce6a8';
    if (ds >= 40) return 'var(--text2)';
    return 'var(--red)';
  }

  // --- Sorting ---
  function sortPlayers(list) {
    var col = COLUMNS.find(function (c) { return c.key === sortCol; });
    if (!col) return list;
    return list.slice().sort(function (a, b) {
      var va = col.numeric ? (Number(a[col.key]) || 0) : (a[col.key] || '');
      var vb = col.numeric ? (Number(b[col.key]) || 0) : (b[col.key] || '');
      if (va < vb) return -sortDir;
      if (va > vb) return sortDir;
      return 0;
    });
  }
  function setSort(key) {
    if (sortCol === key) { sortDir = -sortDir; }
    else { sortCol = key; sortDir = -1; }
    renderMarket(); renderHeaders();
  }
  window.setSort = setSort;

  function renderHeaders() {
    var thead = document.querySelector('.player-table thead tr');
    if (!thead) return;
    var cells = thead.querySelectorAll('th.sortable');
    cells.forEach(function (th) {
      var key = th.getAttribute('data-key');
      if (key === sortCol) {
        th.classList.add('sorted');
        th.classList.toggle('asc', sortDir === 1);
        th.classList.toggle('desc', sortDir === -1);
      } else {
        th.classList.remove('sorted', 'asc', 'desc');
      }
    });
  }

  // --- Player list (table on desktop, cards on mobile) ---
  function isMobile() { return window.matchMedia('(max-width: 760px)').matches; }

  function actionButtons(p, isTaken, alreadyMine, limitReached) {
    if (alreadyMine) return '<button class="btn-mine" disabled>W składzie</button>';
    if (isTaken) return '<button class="btn-taken" disabled>Zajęty</button>';
    if (limitReached) return '<button class="btn-taken" disabled>Limit pozycji</button>';
    return '<button class="btn-pick" onclick="takePlayer(\'' + p.id + '\', true)">Wybierz</button>' +
      '<button class="btn-taken" onclick="markTaken(\'' + p.id + '\')">Zajęty</button>';
  }

  function injuryTag(p) {
    if (!p.injury_flag) return '';
    var c = (p.chance !== null && p.chance !== undefined) ? ' ' + p.chance + '%' : '';
    var tip = esc(p.news || p.injury_flag);
    return ' <span class="injury-tag" title="' + tip + '">⚕ ' + esc(p.injury_flag) + c + '</span>';
  }

  function renderMarket() {
    var q = (document.getElementById('search').value || '').trim().toLowerCase();
    var pos = document.getElementById('filter-pos').value;
    var club = document.getElementById('filter-club').value;
    var status = document.getElementById('filter-status').value;
    var taken = pickedIds();
    var myCounts = myPicksByPos();

    var filtered = players.filter(function (p) {
      if (pos && pos !== 'ALL' && p.position !== pos) return false;
      if (club && p.club !== club) return false;
      if (status === 'fit') {
        if (p.status !== 'available' || taken[p.id]) return false;
      } else if (status === 'unfit') {
        if (p.status === 'available') return false;
      }
      if (q && p.name.toLowerCase().indexOf(q) === -1
          && (p.full_name || '').toLowerCase().indexOf(q) === -1
          && p.club.toLowerCase().indexOf(q) === -1) return false;
      return true;
    });

    var sorted = sortPlayers(filtered);

    document.getElementById('market-count').textContent =
      filtered.filter(function (p) { return !taken[p.id]; }).length + ' / ' + filtered.length;

    var mobile = isMobile();
    document.querySelector('.table-wrap').style.display = mobile ? 'none' : '';
    document.getElementById('player-cards').style.display = mobile ? 'block' : 'none';

    if (mobile) {
      var ch = '';
      sorted.forEach(function (p) {
        var isTaken = !!taken[p.id];
        var alreadyMine = state.picks.some(function (x) { return x.playerId === p.id && x.mine; });
        var limitReached = !isTaken && !alreadyMine && myCounts[p.position] >= SQUAD_LIMITS[p.position];
        var ds = p.draft_score || 0;
        var btns = actionButtons(p, isTaken, alreadyMine, limitReached);
        ch += '<div class="pcard' + (isTaken ? ' taken' : '') + '">' +
          '<div class="pcard-head">' +
            '<span class="pos-badge ' + p.position.toLowerCase() + '">' + p.position + '</span>' +
            '<div class="pcard-id">' +
              '<div class="pcard-name">' + esc(p.name) + '</div>' +
              '<div class="pcard-club">' + esc(p.club) + ' · £' + p.price.toFixed(1) + 'm' + injuryTag(p) + '</div>' +
            '</div>' +
            '<div class="pcard-ds" style="color:' + scoreTextColor(ds) + '">' + ds + '</div>' +
          '</div>' +
          '<div class="pcard-stats">' +
            '<span><b>' + (p.points_last_season || 0).toFixed(0) + '</b>Pkt</span>' +
            '<span><b>' + (p.form || 0).toFixed(1) + '</b>Forma</span>' +
            '<span><b>' + (p.xG || 0).toFixed(1) + '</b>xG</span>' +
            '<span><b>' + (p.xA || 0).toFixed(1) + '</b>xA</span>' +
            '<span><b>' + (p.ict_index || 0).toFixed(0) + '</b>ICT</span>' +
            '<span><b>' + (p.xP || 0).toFixed(1) + '</b>xP</span>' +
            '<span><b>' + Math.round(p.projected_points || 0) + '</b>Proj</span>' +
          '</div>' +
          '<div class="pcard-actions">' + btns + '</div>' +
        '</div>';
      });
      document.getElementById('player-cards').innerHTML = ch || '<p style="padding:16px;color:var(--text3);text-align:center;">Brak wyników.</p>';
      document.getElementById('player-tbody').innerHTML = '';
    } else {
      var html = '';
      sorted.forEach(function (p) {
        var isTaken = !!taken[p.id];
        var alreadyMine = state.picks.some(function (x) { return x.playerId === p.id && x.mine; });
        var limitReached = !isTaken && !alreadyMine && myCounts[p.position] >= SQUAD_LIMITS[p.position];
        var ds = p.draft_score || 0;
        var bg = isTaken ? 'transparent' : scoreColor(ds);
        var btnHtml = actionButtons(p, isTaken, alreadyMine, limitReached);
        html += '<tr class="' + (isTaken ? 'taken' : '') + '" style="background:' + bg + '">' +
          '<td><span class="pl-name">' + esc(p.name) + injuryTag(p) + '</span><br><span class="pl-club">' + esc(p.club) + '</span></td>' +
          '<td><span class="pos-dot ' + p.position.toLowerCase() + '"></span>' + p.position + '</td>' +
          '<td class="right pl-price">£' + p.price.toFixed(1) + 'm</td>' +
          '<td class="right pl-pts">' + (p.points_last_season || 0).toFixed(0) + '</td>' +
          '<td class="right pl-form">' + (p.form || 0).toFixed(1) + '</td>' +
          '<td class="right pl-xg">' + (p.xG || 0).toFixed(1) + '</td>' +
          '<td class="right pl-xa">' + (p.xA || 0).toFixed(1) + '</td>' +
          '<td class="right pl-ict">' + (p.ict_index || 0).toFixed(0) + '</td>' +
          '<td class="right pl-xp">' + (p.xP || 0).toFixed(1) + '</td>' +
          '<td class="right pl-proj">' + Math.round(p.projected_points || 0) + '</td>' +
          '<td class="right pl-ds" style="color:' + scoreTextColor(ds) + ';font-weight:800;">' + ds + '</td>' +
          '<td class="pl-actions">' + btnHtml + '</td>' +
          '</tr>';
      });
      document.getElementById('player-tbody').innerHTML = html || '<tr><td colspan="12" style="padding:16px;color:var(--text3);text-align:center;">Brak wyników.</td></tr>';
      document.getElementById('player-cards').innerHTML = '';
    }
    renderHeaders();
  }

  // --- Squad ---
  function renderSquad() {
    var picks = myPicks();
    document.getElementById('squad-count').textContent = picks.length + '/15';
    var counts = myPicksByPos();
    var html = '';
    POSITIONS.forEach(function (pos) {
      var limit = SQUAD_LIMITS[pos];
      var cnt = counts[pos];
      var fillCls = cnt >= limit ? 'full' : (cnt >= limit - 1 && limit > 1 ? 'limit' : 'ok');
      html += '<div class="squad-group">' +
        '<div class="squad-group-title">' + POS_LABEL[pos] +
        ' <span class="fill ' + fillCls + '">' + cnt + '/' + limit + '</span></div>' +
        '<div class="squad-picks">';
      if (cnt === 0) {
        html += '<div class="squad-empty">—</div>';
      } else {
        picks.forEach(function (item) {
          var p = players.find(function (x) { return x.id === item.playerId; });
          if (!p || p.position !== pos) return;
          html += '<div class="squad-pick">' +
            '<span class="sq-pos" style="background:var(--pos-' + pos.toLowerCase() + ')">' + pos + '</span>' +
            '<span class="sq-name">' + esc(p.name) + '</span>' +
            '<span class="sq-club">' + esc(p.club) + ' · £' + p.price.toFixed(1) + 'm</span>' +
            '</div>';
        });
      }
      html += '</div></div>';
    });
    document.getElementById('squad-content').innerHTML = html;
  }

  // --- Tracker (simplified) ---
  function renderTracker() {
    var total = state.picks.length;
    var myCount = myPicks().length;
    var box = document.getElementById('turnbox');
    box.className = 'turn-indicator';
    document.getElementById('turn-label').textContent = myCount + ' / 15 w składzie';
    document.getElementById('turn-sub').textContent = total + ' wybranych łącznie';
  }

  function renderAll() {
    renderTracker();
    renderMarket();
    renderSquad();
  }

  // --- Table header ---
  function buildTableHead() {
    var ths = COLUMNS.map(function (c) {
      var arrow = (c.key === sortCol) ? (sortDir === 1 ? ' ▴' : ' ▾') : '';
      return '<th class="sortable" data-key="' + c.key + '" onclick="setSort(\'' + c.key + '\')">' + c.label + arrow + '</th>';
    }).join('');
    ths += '<th></th>';
    document.querySelector('.player-table thead tr').innerHTML = ths;
  }

  // --- Events ---
  document.addEventListener('DOMContentLoaded', function () {
    buildTableHead();
    document.getElementById('search').addEventListener('input', renderMarket);
    document.getElementById('filter-pos').addEventListener('change', renderMarket);
    document.getElementById('filter-club').addEventListener('change', renderMarket);
    document.getElementById('filter-status').addEventListener('change', renderMarket);
    var _lastMobile = isMobile();
    window.addEventListener('resize', function () {
      var m = isMobile();
      if (m !== _lastMobile) { _lastMobile = m; renderMarket(); }
    });
    init();
  });

})();
