from flask import Flask, request, jsonify, session, render_template_string
from flask_session import Session
import os, time, random, string
from datetime import datetime

app = Flask(__name__)
app.config["SECRET_KEY"] = "cipher-sprint-secret-key-2024"
app.config["SESSION_TYPE"] = "filesystem"
app.config["SESSION_FILE_DIR"] = "./.flask_session"
os.makedirs("./.flask_session", exist_ok=True)
Session(app)

LEADERBOARD = [
    {"player_name": "ZeroX", "score": 4200, "rounds": 10, "best_streak": 8, "date": "2024-01-15", "total_time": 280},
    {"player_name": "Cryptra", "score": 3650, "rounds": 9, "best_streak": 6, "date": "2024-01-14", "total_time": 310},
    {"player_name": "NullByte", "score": 3120, "rounds": 8, "best_streak": 5, "date": "2024-01-13", "total_time": 295},
    {"player_name": "Enigma", "score": 2840, "rounds": 7, "best_streak": 4, "date": "2024-01-12", "total_time": 320},
    {"player_name": "Hashling", "score": 2100, "rounds": 6, "best_streak": 3, "date": "2024-01-11", "total_time": 340},
]

# Cipher implementations
def caesar_encode(text, shift):
    out = []
    for c in text.upper():
        if c.isalpha():
            out.append(chr((ord(c) - 65 + shift) % 26 + 65))
        else:
            out.append(c)
    return "".join(out)

def atbash_encode(text):
    out = []
    for c in text.upper():
        if c.isalpha():
            out.append(chr(90 - (ord(c) - 65)))
        else:
            out.append(c)
    return "".join(out)

def vigenere_encode(text, key):
    out = []
    ki = 0
    key = key.upper()
    for c in text.upper():
        if c.isalpha():
            shift = ord(key[ki % len(key)]) - 65
            out.append(chr((ord(c) - 65 + shift) % 26 + 65))
            ki += 1
        else:
            out.append(c)
    return "".join(out)

def railfence_encode(text, rails):
    text = text.upper()
    fence = [[] for _ in range(rails)]
    rail = 0
    direction = 1
    for c in text:
        fence[rail].append(c)
        if rail == 0:
            direction = 1
        elif rail == rails - 1:
            direction = -1
        rail += direction
    return "".join("".join(r) for r in fence)

# Puzzle bank - 10 rounds
PUZZLES = [
    # Easy (1-3): Caesar & Atbash
    {"cipher": "caesar", "key": 3, "plain": "HELLO WORLD", "difficulty": "easy", "time": 60, "max_hints": 3, "explain": "Each letter shifted by 3 positions in the alphabet."},
    {"cipher": "atbash", "key": None, "plain": "SECRET CODE", "difficulty": "easy", "time": 60, "max_hints": 3, "explain": "A becomes Z, B becomes Y — the alphabet reversed."},
    {"cipher": "caesar", "key": 7, "plain": "MEET ME AT DAWN", "difficulty": "easy", "time": 55, "max_hints": 3, "explain": "Caesar shift of 7 positions."},
    # Medium (4-6): Vigenère & harder Caesar
    {"cipher": "caesar", "key": 13, "plain": "KNOWLEDGE IS POWER", "difficulty": "medium", "time": 50, "max_hints": 4, "explain": "ROT13 — shift of 13 makes it self-inverse."},
    {"cipher": "vigenere", "key": "KEY", "plain": "ATTACK AT DAWN", "difficulty": "medium", "time": 50, "max_hints": 4, "explain": "Vigenère with key 'KEY' — each letter shifted by K, E, Y repeating."},
    {"cipher": "vigenere", "key": "LEMON", "plain": "HIDDEN MESSAGE", "difficulty": "medium", "time": 45, "max_hints": 4, "explain": "Vigenère with key 'LEMON'."},
    # Hard (7-10): Rail Fence & complex Vigenère
    {"cipher": "railfence", "key": 3, "plain": "DEFEND THE EAST WALL", "difficulty": "hard", "time": 40, "max_hints": 5, "explain": "Rail Fence with 3 rails — letters zig-zag down and up."},
    {"cipher": "vigenere", "key": "CIPHER", "plain": "BREAK THE CODE NOW", "difficulty": "hard", "time": 40, "max_hints": 5, "explain": "Vigenère with key 'CIPHER'."},
    {"cipher": "railfence", "key": 4, "plain": "WE ARE DISCOVERED", "difficulty": "hard", "time": 35, "max_hints": 5, "explain": "Rail Fence with 4 rails."},
    {"cipher": "vigenere", "key": "SPRINT", "plain": "VICTORY IS NEAR", "difficulty": "hard", "time": 35, "max_hints": 5, "explain": "Final boss — Vigenère with key 'SPRINT'."},
]

def encode_puzzle(p):
    plain = p["plain"]
    if p["cipher"] == "caesar":
        return caesar_encode(plain, p["key"])
    if p["cipher"] == "atbash":
        return atbash_encode(plain)
    if p["cipher"] == "vigenere":
        return vigenere_encode(plain, p["key"])
    if p["cipher"] == "railfence":
        return railfence_encode(plain, p["key"])
    return plain

def normalize(s):
    return "".join(c for c in s.upper() if c.isalnum())

def streak_multiplier(streak):
    if streak >= 8: return 2.5
    if streak >= 5: return 2.0
    if streak >= 3: return 1.5
    return 1.0

def cipher_display_name(c):
    return {"caesar": "CAESAR CIPHER", "atbash": "ATBASH CIPHER", "vigenere": "VIGENÈRE CIPHER", "railfence": "RAIL FENCE CIPHER"}[c]

def get_alpha_positions(text):
    """Indices where alphabetical characters appear in plaintext."""
    return [i for i, c in enumerate(text) if c.isalpha()]

@app.route("/")
def index():
    return render_template_string(INDEX_HTML)

@app.route("/static/app.js")
def js():
    return APP_JS, 200, {"Content-Type": "application/javascript"}

@app.route("/static/styles.css")
def css():
    return STYLES_CSS, 200, {"Content-Type": "text/css"}

@app.route("/api/game/start", methods=["POST"])
def game_start():
    data = request.get_json() or {}
    name = (data.get("player_name") or "").strip()[:20]
    if not name:
        return jsonify({"error": "Player name required"}), 400
    session.clear()
    session["player_name"] = name
    session["round"] = 1
    session["score"] = 0
    session["streak"] = 0
    session["best_streak"] = 0
    session["lives"] = 3
    session["hints_used"] = 0
    session["revealed_positions"] = []
    session["round_start"] = time.time()
    session["game_start"] = time.time()
    session["active"] = True
    session["session_id"] = "s_" + "".join(random.choices(string.ascii_lowercase + string.digits, k=8))
    return jsonify({"session_id": session["session_id"], "player_name": name, "round": 1, "score": 0, "streak": 0})

@app.route("/api/game/round", methods=["GET"])
def game_round():
    if not session.get("active"):
        return jsonify({"error": "No active game"}), 400
    r = session["round"]
    if r > len(PUZZLES):
        return jsonify({"error": "Game complete"}), 400
    p = PUZZLES[r - 1]
    ciphertext = encode_puzzle(p)
    # reset per-round state
    if "current_round_idx" not in session or session.get("current_round_idx") != r:
        session["current_round_idx"] = r
        session["hints_used"] = 0
        session["revealed_positions"] = []
        session["round_start"] = time.time()
    return jsonify({
        "round": r,
        "cipher_type": p["cipher"],
        "cipher_name": cipher_display_name(p["cipher"]),
        "ciphertext": ciphertext,
        "plaintext_length": len(p["plain"]),
        "total_letters": sum(1 for c in p["plain"] if c.isalpha()),
        "max_hints": p["max_hints"],
        "time_limit": p["time"],
        "difficulty": p["difficulty"],
        "hints_used": session.get("hints_used", 0),
        "revealed_positions": session.get("revealed_positions", []),
        "revealed_letters": {str(i): PUZZLES[r-1]["plain"][i] for i in session.get("revealed_positions", [])},
        "score": session["score"],
        "streak": session["streak"],
        "lives": session["lives"],
        "player_name": session["player_name"],
        "total_rounds": len(PUZZLES),
    })

@app.route("/api/game/hint", methods=["POST"])
def game_hint():
    if not session.get("active"):
        return jsonify({"error": "No active game"}), 400
    r = session["round"]
    p = PUZZLES[r - 1]
    if session["hints_used"] >= p["max_hints"]:
        return jsonify({"error": "No more hints available"}), 400
    alpha_positions = get_alpha_positions(p["plain"])
    remaining = [pos for pos in alpha_positions if pos not in session["revealed_positions"]]
    if not remaining:
        return jsonify({"error": "Everything already revealed"}), 400
    pos = random.choice(remaining)
    letter = p["plain"][pos]
    session["revealed_positions"] = session["revealed_positions"] + [pos]
    session["hints_used"] += 1
    penalty = 50
    session["score"] = max(0, session["score"] - penalty)
    return jsonify({
        "position": pos,
        "letter": letter,
        "hints_used": session["hints_used"],
        "score_penalty": penalty,
        "current_score": session["score"],
        "revealed_positions": session["revealed_positions"],
    })

@app.route("/api/game/submit", methods=["POST"])
def game_submit():
    if not session.get("active"):
        return jsonify({"error": "No active game"}), 400
    data = request.get_json() or {}
    answer = data.get("answer", "")
    r = session["round"]
    p = PUZZLES[r - 1]
    elapsed = time.time() - session["round_start"]
    correct = normalize(answer) == normalize(p["plain"])
    if correct:
        base = 300
        diff_bonus = {"easy": 0, "medium": 100, "hard": 200}[p["difficulty"]]
        time_bonus = max(0, int((p["time"] - elapsed) * 3))
        mult = streak_multiplier(session["streak"])
        raw = (base + diff_bonus + time_bonus) * mult
        points = int(raw)
        session["score"] += points
        session["streak"] += 1
        session["best_streak"] = max(session["best_streak"], session["streak"])
        streak_bonus_val = int((mult - 1.0) * (base + diff_bonus + time_bonus))
        next_round = r + 1
        game_over = next_round > len(PUZZLES)
        cipher_key_display = ""
        if p["cipher"] == "caesar":
            cipher_key_display = f"Caesar shift: {p['key']}"
        elif p["cipher"] == "atbash":
            cipher_key_display = "Atbash: A↔Z, B↔Y, …"
        elif p["cipher"] == "vigenere":
            cipher_key_display = f"Vigenère key: {p['key']}"
        elif p["cipher"] == "railfence":
            cipher_key_display = f"Rail Fence rails: {p['key']}"
        if not game_over:
            session["round"] = next_round
        else:
            # Mark all rounds complete so game_end sees correct count
            session["round"] = next_round
        return jsonify({
            "correct": True,
            "plaintext": p["plain"],
            "points_earned": points,
            "time_bonus": time_bonus,
            "streak": session["streak"],
            "streak_bonus": streak_bonus_val,
            "new_score": session["score"],
            "round_complete": True,
            "next_round": next_round if not game_over else None,
            "game_over": game_over,
            "cipher_key": cipher_key_display,
            "explanation": p["explain"],
            "lives": session["lives"],
        })
    else:
        session["lives"] -= 1
        session["streak"] = 0
        game_over = session["lives"] <= 0
        return jsonify({
            "correct": False,
            "lives_remaining": session["lives"],
            "game_over": game_over,
            "streak": 0,
            "message": "Wrong decode. Try again or request a hint." if not game_over else "Game over — out of lives!",
        })

@app.route("/api/game/end", methods=["POST"])
def game_end():
    if not session.get("player_name"):
        return jsonify({"error": "No active game"}), 400
    final_score = session.get("score", 0)
    # rounds_completed is how many rounds were actually finished
    current_round = session.get("round", 1)
    rounds_completed = min(current_round - 1, len(PUZZLES))
    total_time = int(time.time() - session.get("game_start", time.time()))
    name = session["player_name"]
    # Personal best check
    prior_best = max([e["score"] for e in LEADERBOARD if e["player_name"] == name], default=0)
    personal_best = final_score > prior_best
    record = {
        "player_name": name,
        "score": final_score,
        "rounds": rounds_completed,
        "best_streak": session.get("best_streak", 0),
        "date": datetime.now().strftime("%Y-%m-%d"),
        "total_time": total_time,
    }
    LEADERBOARD.append(record)
    LEADERBOARD.sort(key=lambda x: x["score"], reverse=True)
    while len(LEADERBOARD) > 20:
        LEADERBOARD.pop()
    rank = next((i + 1 for i, e in enumerate(LEADERBOARD) if e is record), None)
    session["active"] = False
    return jsonify({
        "player_name": name,
        "final_score": final_score,
        "rounds_completed": rounds_completed,
        "best_streak": session.get("best_streak", 0),
        "total_time": total_time,
        "leaderboard_rank": rank,
        "personal_best": personal_best,
    })

@app.route("/api/leaderboard", methods=["GET"])
def leaderboard():
    limit = min(int(request.args.get("limit", 10)), 20)
    entries = []
    for i, e in enumerate(LEADERBOARD[:limit]):
        entries.append({
            "rank": i + 1,
            "player_name": e["player_name"],
            "score": e["score"],
            "rounds": e["rounds"],
            "best_streak": e["best_streak"],
            "date": e["date"],
            "total_time": e.get("total_time", 0),
        })
    return jsonify({"entries": entries, "total_players": len(LEADERBOARD)})

@app.route("/api/game/state", methods=["GET"])
def game_state():
    if not session.get("active"):
        return jsonify({"active": False})
    return game_round()


INDEX_HTML = r"""<!DOCTYPE html>
<html lang="en" data-bs-theme="dark">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>🔐 CipherSprint — Decode faster. Decode smarter.</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.0/font/bootstrap-icons.css">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/static/styles.css">
</head>
<body>
<header class="cs-header sticky-top">
  <div class="container d-flex align-items-center justify-content-between py-3">
    <div class="cs-logo"><span class="glow">🔐</span> CipherSprint</div>
    <div class="d-flex align-items-center gap-3">
      <div id="hud" class="hud d-none">
        <span class="hud-pill"><i class="bi bi-person-fill"></i> <span id="hud-name">—</span></span>
        <span class="hud-pill score"><i class="bi bi-trophy-fill"></i> <span id="hud-score">0</span></span>
        <span class="hud-pill" id="hud-lives">❤️❤️❤️</span>
      </div>
      <button class="btn btn-outline-info btn-sm" id="btn-leaderboard"><i class="bi bi-bar-chart-fill"></i> Leaderboard</button>
    </div>
  </div>
</header>

<main class="container my-4">

  <!-- LANDING -->
  <section id="screen-landing" class="screen active">
    <div class="hero text-center p-5 rounded-4">
      <div class="cipher-bg"></div>
      <h1 class="display-3 fw-bold mb-3 hero-title">CipherSprint</h1>
      <p class="lead mb-4">Race the clock. Crack the code. Climb the leaderboard.</p>
      <div class="row justify-content-center mb-4">
        <div class="col-md-8">
          <div class="row g-3">
            <div class="col-md-4"><div class="rule-card"><i class="bi bi-lightning-charge-fill text-warning"></i><h6>Decode Fast</h6><small>Faster decodes = bigger time bonus</small></div></div>
            <div class="col-md-4"><div class="rule-card"><i class="bi bi-eye-fill text-info"></i><h6>Use Hints Wisely</h6><small>Each hint costs 50 points</small></div></div>
            <div class="col-md-4"><div class="rule-card"><i class="bi bi-fire text-danger"></i><h6>Build Streaks</h6><small>3+ correct in a row = score multiplier</small></div></div>
          </div>
        </div>
      </div>
      <div class="cipher-chain mb-4">
        <span class="chain-item">CAESAR</span><i class="bi bi-arrow-right"></i>
        <span class="chain-item">ATBASH</span><i class="bi bi-arrow-right"></i>
        <span class="chain-item">VIGENÈRE</span><i class="bi bi-arrow-right"></i>
        <span class="chain-item">RAIL FENCE</span>
      </div>
      <div class="row justify-content-center">
        <div class="col-md-5">
          <div class="input-group input-group-lg mb-3">
            <span class="input-group-text"><i class="bi bi-person-circle"></i></span>
            <input id="player-name" type="text" class="form-control" placeholder="Enter your codename" maxlength="20">
          </div>
          <button id="btn-start" class="btn btn-accent btn-lg w-100">
            <i class="bi bi-play-fill"></i> START DECODING
          </button>
        </div>
      </div>
    </div>
  </section>

  <!-- GAME ARENA -->
  <section id="screen-game" class="screen">
    <div class="cipher-banner d-flex justify-content-between align-items-center p-3 rounded-4 mb-3">
      <div>
        <div class="text-muted small">CURRENT CIPHER</div>
        <h3 id="cipher-name" class="mb-0">—</h3>
      </div>
      <div class="text-end">
        <div class="text-muted small">DIFFICULTY</div>
        <span id="difficulty-badge" class="badge bg-secondary">—</span>
      </div>
    </div>

    <div class="row g-3 mb-3">
      <div class="col-md-8">
        <div class="card arena-card p-4">
          <div class="text-muted small mb-2">ENCRYPTED MESSAGE</div>
          <div id="ciphertext-display" class="ciphertext-area"></div>
          <hr class="my-3">
          <div class="text-muted small mb-2">YOUR DECODE</div>
          <div id="plaintext-display" class="plaintext-area"></div>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card arena-card p-3 mb-3 text-center">
          <div class="text-muted small">TIME REMAINING</div>
          <div class="timer-ring-wrap mx-auto my-2">
            <svg class="timer-ring" width="120" height="120" viewBox="0 0 120 120">
              <circle cx="60" cy="60" r="52" stroke="#222" stroke-width="8" fill="none"></circle>
              <circle id="timer-circle" cx="60" cy="60" r="52" stroke="var(--accent)" stroke-width="8" fill="none"
                stroke-dasharray="326.7" stroke-dashoffset="0" transform="rotate(-90 60 60)"></circle>
            </svg>
            <div id="timer-text" class="timer-text">60</div>
          </div>
        </div>
        <div class="card arena-card p-3 mb-3">
          <div class="d-flex justify-content-between mb-1"><span class="text-muted small">ROUND</span><span id="round-label">1 / 10</span></div>
          <div class="progress mb-3" style="height:8px"><div id="round-progress" class="progress-bar bg-info" style="width:10%"></div></div>
          <div class="d-flex justify-content-between"><span class="text-muted small">SCORE</span><span id="game-score" class="fw-bold text-warning">0</span></div>
          <div class="d-flex justify-content-between"><span class="text-muted small">STREAK</span><span id="game-streak">—</span></div>
          <div class="d-flex justify-content-between"><span class="text-muted small">HINTS</span><span id="hint-counter">0 / 3</span></div>
        </div>
      </div>
    </div>

    <div class="card arena-card p-3">
      <div class="input-group input-group-lg mb-2">
        <span class="input-group-text"><i class="bi bi-keyboard"></i></span>
        <input id="answer-input" type="text" class="form-control" placeholder="Type your decoded message…" autocomplete="off">
      </div>
      <div class="d-flex gap-2">
        <button id="btn-submit" class="btn btn-accent flex-grow-1"><i class="bi bi-check-circle-fill"></i> SUBMIT</button>
        <button id="btn-hint" class="btn btn-outline-warning"><i class="bi bi-lightbulb-fill"></i> GET HINT (-50)</button>
      </div>
      <div id="round-feedback" class="round-feedback mt-3 d-none"></div>
    </div>
  </section>

  <!-- LEADERBOARD -->
  <section id="screen-leaderboard" class="screen">
    <div class="card arena-card p-4">
      <div class="d-flex justify-content-between align-items-center mb-3">
        <h3 class="mb-0"><i class="bi bi-trophy-fill text-warning"></i> Leaderboard</h3>
        <button class="btn btn-outline-secondary btn-sm" id="btn-close-leaderboard"><i class="bi bi-x-lg"></i> Close</button>
      </div>
      <div class="table-responsive">
        <table class="table table-dark table-hover leaderboard-table">
          <thead>
            <tr>
              <th>#</th><th>Player</th>
              <th class="sortable" data-sort="score">Score <i class="bi bi-caret-down-fill"></i></th>
              <th class="sortable" data-sort="rounds">Rounds</th>
              <th class="sortable" data-sort="best_streak">Streak</th>
              <th>Date</th>
            </tr>
          </thead>
          <tbody id="leaderboard-body"></tbody>
        </table>
      </div>
    </div>
  </section>
</main>

<!-- GAME OVER MODAL -->
<div class="modal fade" id="overlay-gameover" tabindex="-1">
  <div class="modal-dialog modal-dialog-centered">
    <div class="modal-content gameover-modal">
      <div class="modal-header border-0">
        <h4 class="modal-title">🏁 Run Complete</h4>
      </div>
      <div class="modal-body text-center">
        <div id="pb-badge" class="pb-badge d-none mb-2">★ NEW PERSONAL BEST ★</div>
        <div class="display-4 fw-bold text-warning" id="final-score">0</div>
        <div class="text-muted mb-3">FINAL SCORE</div>
        <div class="row text-center">
          <div class="col"><div class="stat-num" id="final-rounds">0</div><div class="stat-lbl">Rounds</div></div>
          <div class="col"><div class="stat-num" id="final-streak">0</div><div class="stat-lbl">Best Streak</div></div>
          <div class="col"><div class="stat-num" id="final-time">0s</div><div class="stat-lbl">Total Time</div></div>
          <div class="col"><div class="stat-num" id="final-rank">—</div><div class="stat-lbl">Rank</div></div>
        </div>
      </div>
      <div class="modal-footer border-0">
        <button class="btn btn-outline-secondary" id="btn-change-name">Change Name</button>
        <button class="btn btn-outline-info" id="btn-view-lb">View Leaderboard</button>
        <button class="btn btn-accent" id="btn-play-again">Play Again</button>
      </div>
    </div>
  </div>
</div>

<footer class="text-center py-4 text-muted small">
  CipherSprint v1.0 — Decode faster. Decode smarter. &nbsp;|&nbsp;
  <span>🛠️ Caesar · Atbash · Vigenère · Rail Fence</span>
</footer>

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
<script src="/static/app.js"></script>
</body>
</html>
"""

STYLES_CSS = r"""
:root{
  --bg:#070b14;
  --surface:#0f1626;
  --surface-2:#172238;
  --accent:#00f0c8;
  --accent-2:#7c5cff;
  --danger:#ff4d6d;
  --warning:#ffc857;
  --text:#e6edf7;
  --muted:#8a93a6;
}
*{box-sizing:border-box}
body{
  background:var(--bg);
  color:var(--text);
  font-family:'Inter',sans-serif;
  min-height:100vh;
  background-image:
    radial-gradient(circle at 20% 10%,rgba(124,92,255,.15),transparent 40%),
    radial-gradient(circle at 80% 80%,rgba(0,240,200,.12),transparent 40%);
}
.cs-header{
  background:rgba(7,11,20,.85);
  backdrop-filter:blur(10px);
  border-bottom:1px solid rgba(255,255,255,.06);
}
.cs-logo{
  font-weight:700;font-size:1.4rem;
  background:linear-gradient(90deg,var(--accent),var(--accent-2));
  -webkit-background-clip:text;background-clip:text;color:transparent;
}
.glow{filter:drop-shadow(0 0 6px var(--accent))}
.hud{display:flex;gap:.5rem;align-items:center}
.hud-pill{
  background:var(--surface-2);padding:.35rem .7rem;border-radius:999px;
  font-size:.85rem;border:1px solid rgba(255,255,255,.08);
}
.hud-pill.score{color:var(--warning);font-weight:600}

.screen{display:none;animation:fadeIn .3s ease}
.screen.active{display:block}
@keyframes fadeIn{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}

.hero{
  position:relative;overflow:hidden;
  background:linear-gradient(135deg,rgba(124,92,255,.12),rgba(0,240,200,.08));
  border:1px solid rgba(255,255,255,.08);
}
.hero-title{
  background:linear-gradient(90deg,var(--accent),var(--accent-2),var(--warning));
  -webkit-background-clip:text;background-clip:text;color:transparent;
  letter-spacing:-.02em;
}
.cipher-bg{
  position:absolute;inset:0;opacity:.06;font-family:'JetBrains Mono',monospace;
  font-size:18px;line-height:1.4;white-space:pre;pointer-events:none;
  background:repeating-linear-gradient(0deg,transparent 0,transparent 28px,rgba(0,240,200,.08) 29px);
}
.rule-card{
  background:var(--surface);padding:1.2rem;border-radius:12px;
  border:1px solid rgba(255,255,255,.06);height:100%;
  transition:all .2s ease;
}
.rule-card:hover{transform:translateY(-2px);border-color:var(--accent)}
.rule-card i{font-size:1.8rem;display:block;margin-bottom:.4rem}
.rule-card h6{margin:0 0 .2rem}
.cipher-chain{
  display:flex;justify-content:center;align-items:center;gap:.6rem;flex-wrap:wrap;
}
.chain-item{
  background:var(--surface-2);padding:.4rem .9rem;border-radius:8px;
  font-family:'JetBrains Mono',monospace;font-size:.85rem;
  border:1px solid rgba(0,240,200,.3);color:var(--accent);
}

.btn-accent{
  background:linear-gradient(90deg,var(--accent),var(--accent-2));
  color:#031018;font-weight:700;border:none;
  transition:all .2s ease;
}
.btn-accent:hover{transform:translateY(-2px);box-shadow:0 8px 24px rgba(0,240,200,.3);color:#031018}

.cipher-banner{
  background:linear-gradient(90deg,rgba(124,92,255,.18),rgba(0,240,200,.1));
  border:1px solid rgba(255,255,255,.08);
}

.arena-card{
  background:var(--surface);border:1px solid rgba(255,255,255,.07);
  border-radius:14px;
}

.ciphertext-area, .plaintext-area{
  font-family:'JetBrains Mono',monospace;
  display:flex;flex-wrap:wrap;gap:6px;padding:8px 0;min-height:48px;
}
.cipher-tile{
  width:36px;height:44px;display:flex;align-items:center;justify-content:center;
  background:var(--surface-2);border:1px solid rgba(255,255,255,.08);
  border-radius:6px;font-weight:700;font-size:1.1rem;color:var(--text);
}
.cipher-tile.space{background:transparent;border:none;width:12px}
.plaintext-tile{
  width:36px;height:44px;display:flex;align-items:center;justify-content:center;
  background:rgba(0,240,200,.05);border:1px dashed rgba(0,240,200,.2);
  border-radius:6px;font-family:'JetBrains Mono',monospace;font-weight:700;
  color:var(--muted);
}
.plaintext-tile.space{background:transparent;border:none;width:12px}
.plaintext-tile.revealed{
  background:rgba(0,240,200,.18);border:1px solid var(--accent);
  color:var(--accent);
  animation:flash .6s ease;
  box-shadow:0 0 12px rgba(0,240,200,.4);
}
@keyframes flash{
  0%{transform:scale(0.5) rotate(-10deg);opacity:0}
  60%{transform:scale(1.2);background:var(--accent);color:#000}
  100%{transform:scale(1);opacity:1}
}

.timer-ring-wrap{position:relative;width:120px;height:120px}
.timer-text{
  position:absolute;inset:0;display:flex;align-items:center;justify-content:center;
  font-size:1.8rem;font-weight:700;font-family:'JetBrains Mono',monospace;
}
.timer-ring circle{transition:stroke-dashoffset .3s linear, stroke .3s ease}
.timer-urgent #timer-circle{stroke:var(--danger)}
.timer-urgent .timer-text{color:var(--danger);animation:pulse .6s infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.5}}

.round-feedback{padding:1rem;border-radius:10px}
.round-feedback.correct{background:rgba(0,240,200,.1);border:1px solid var(--accent)}
.round-feedback.wrong{background:rgba(255,77,109,.1);border:1px solid var(--danger);animation:shake .4s}
@keyframes shake{
  0%,100%{transform:translateX(0)}
  25%{transform:translateX(-6px)}
  75%{transform:translateX(6px)}
}

.lives-lost{animation:lifeShake .4s}
@keyframes lifeShake{
  0%,100%{transform:translateX(0);color:var(--text)}
  50%{transform:translateX(8px);color:var(--danger)}
}

.leaderboard-table th{cursor:pointer;user-select:none;color:var(--muted);font-size:.85rem;text-transform:uppercase}
.leaderboard-table th.sortable:hover{color:var(--accent)}
.leaderboard-table .self-row{background:rgba(255,200,87,.15) !important}
.leaderboard-table .self-row td{color:var(--warning);font-weight:600}

.gameover-modal{
  background:linear-gradient(135deg,var(--surface),var(--surface-2));
  border:1px solid rgba(0,240,200,.3);
  border-radius:16px;
}
.pb-badge{
  background:linear-gradient(90deg,var(--warning),var(--danger));
  color:#000;font-weight:700;padding:.4rem;border-radius:8px;
  letter-spacing:.2em;
}
.stat-num{font-size:1.4rem;font-weight:700;color:var(--accent)}
.stat-lbl{color:var(--muted);font-size:.8rem;text-transform:uppercase}

.score-pop{
  position:fixed;color:var(--warning);font-weight:700;font-size:1.4rem;
  pointer-events:none;animation:scorePop 1.2s ease forwards;z-index:2000;
}
@keyframes scorePop{
  0%{opacity:0;transform:translateY(0) scale(.8)}
  20%{opacity:1;transform:translateY(-10px) scale(1.2)}
  100%{opacity:0;transform:translateY(-60px) scale(1)}
}
"""

APP_JS = r"""
const $ = (q) => document.querySelector(q);
const $$ = (q) => document.querySelectorAll(q);

const state = {
  active:false, round:1, totalRounds:10, score:0, streak:0, lives:3,
  cipher_type:null, ciphertext:"", plaintext_length:0,
  max_hints:3, hints_used:0, time_limit:60, time_left:60,
  revealed_positions:[], revealed_letters:{},
  player_name:"",
  timerInterval:null, timerStart:0,
  sortKey:"score", sortDir:"desc",
  plaintext_spaces: [],
};

function show(screen){
  $$(".screen").forEach(s=>s.classList.remove("active"));
  $(screen).classList.add("active");
}

function updateHUD(){
  if(state.active){
    $("#hud").classList.remove("d-none");
    $("#hud-name").textContent = state.player_name;
    $("#hud-score").textContent = state.score;
    const hearts = "❤️".repeat(state.lives) + "🖤".repeat(Math.max(0,3-state.lives));
    const el = $("#hud-lives");
    if(el.textContent !== hearts){
      el.textContent = hearts;
      el.classList.remove("lives-lost"); void el.offsetWidth; el.classList.add("lives-lost");
    }
  } else {
    $("#hud").classList.add("d-none");
  }
}

function renderCiphertext(){
  const el = $("#ciphertext-display");
  el.innerHTML = "";
  for(const c of state.ciphertext){
    const d = document.createElement("div");
    if(c === " "){ d.className="cipher-tile space"; }
    else { d.className="cipher-tile"; d.textContent=c; }
    el.appendChild(d);
  }
}

function renderPlaintext(){
  const el = $("#plaintext-display");
  el.innerHTML = "";
  // Render plaintext_length tiles; mark spaces using server-provided space positions
  for(let i=0;i<state.plaintext_length;i++){
    const isSpace = state.plaintext_spaces.indexOf(i) !== -1;
    const ch = state.revealed_letters[String(i)];
    const d = document.createElement("div");
    if(isSpace){
      d.className = "plaintext-tile space";
    } else {
      d.className = "plaintext-tile" + (ch ? " revealed" : "");
      d.textContent = ch ? ch : "_";
    }
    el.appendChild(d);
  }
}

function setCipherBanner(){
  const names = {caesar:"⚙️ CAESAR CIPHER", atbash:"🔁 ATBASH CIPHER", vigenere:"🔑 VIGENÈRE CIPHER", railfence:"🌊 RAIL FENCE CIPHER"};
  $("#cipher-name").textContent = names[state.cipher_type] || "—";
  const diff = state.difficulty || "easy";
  const badge = $("#difficulty-badge");
  badge.textContent = diff.toUpperCase();
  badge.className = "badge " + ({easy:"bg-success",medium:"bg-warning text-dark",hard:"bg-danger"}[diff] || "bg-secondary");
}

function startTimer(){
  clearInterval(state.timerInterval);
  state.timerStart = Date.now();
  state.time_left = state.time_limit;
  updateTimer();
  state.timerInterval = setInterval(updateTimer, 100);
}

function updateTimer(){
  const elapsed = (Date.now() - state.timerStart)/1000;
  state.time_left = Math.max(0, state.time_limit - elapsed);
  const circle = $("#timer-circle");
  const C = 2*Math.PI*52;
  const off = C * (1 - state.time_left/state.time_limit);
  circle.setAttribute("stroke-dasharray", C);
  circle.setAttribute("stroke-dashoffset", off);
  $("#timer-text").textContent = Math.ceil(state.time_left);
  const wrap = $(".timer-ring-wrap");
  if(state.time_left < 10) wrap.parentElement.classList.add("timer-urgent");
  else wrap.parentElement.classList.remove("timer-urgent");
  if(state.time_left <= 0){
    clearInterval(state.timerInterval);
    autoSubmitEmpty();
  }
}

async function autoSubmitEmpty(){
  // submit blank — counts as wrong
  await submitAnswer("");
}

async function api(url, opts={}){
  try {
    const r = await fetch(url, {headers:{"Content-Type":"application/json"}, ...opts});
    return r.json();
  } catch(e) {
    return {error: e.message};
  }
}

async function startGame(){
  const name = $("#player-name").value.trim();
  if(!name){ $("#player-name").focus(); return; }
  const btn = $("#btn-start");
  btn.disabled = true; btn.innerHTML='<span class="spinner-border spinner-border-sm"></span> Starting\u2026';
  const res = await api("/api/game/start", {method:"POST", body:JSON.stringify({player_name:name})});
  btn.disabled = false; btn.innerHTML='<i class="bi bi-play-fill"></i> START DECODING';
  if(res.error){ alert(res.error); return; }
  state.active = true;
  state.player_name = res.player_name;
  state.score = 0; state.streak = 0; state.lives = 3;
  updateHUD();
  await loadRound();
  show("#screen-game");
}

async function loadRound(){
  const res = await api("/api/game/round");
  if(res.error){ alert(res.error); return; }
  state.round = res.round;
  state.totalRounds = res.total_rounds;
  state.cipher_type = res.cipher_type;
  state.ciphertext = res.ciphertext;
  state.plaintext_length = res.plaintext_length;
  state.max_hints = res.max_hints;
  state.hints_used = res.hints_used;
  state.time_limit = res.time_limit;
  state.revealed_positions = res.revealed_positions;
  state.revealed_letters = res.revealed_letters;
  state.difficulty = res.difficulty;
  state.score = res.score;
  state.streak = res.streak;
  state.lives = res.lives;
  // Track space positions from server
  state.plaintext_spaces = res.plaintext_spaces || [];
  setCipherBanner();
  renderCiphertext();
  renderPlaintext();
  $("#round-label").textContent = `${state.round} / ${state.totalRounds}`;
  $("#round-progress").style.width = (state.round/state.totalRounds*100) + "%";
  $("#game-score").textContent = state.score;
  $("#game-streak").textContent = state.streak >= 8 ? "\uD83D\uDD25\uD83D\uDD25\uD83D\uDD25 "+state.streak :
                                  state.streak >= 5 ? "\uD83D\uDD25\uD83D\uDD25 "+state.streak :
                                  state.streak >= 3 ? "\uD83D\uDD25 "+state.streak :
                                  state.streak;
  $("#hint-counter").textContent = `${state.hints_used} / ${state.max_hints}`;
  $("#answer-input").value = "";
  $("#answer-input").focus();
  $("#round-feedback").classList.add("d-none");
  updateHUD();
  startTimer();
}

async function getHint(){
  if(state.hints_used >= state.max_hints) return;
  const res = await api("/api/game/hint", {method:"POST", body:"{}"});
  if(res.error){ flashFeedback(res.error, false); return; }
  state.hints_used = res.hints_used;
  state.revealed_positions = res.revealed_positions;
  state.revealed_letters[String(res.position)] = res.letter;
  state.score = res.current_score;
  renderPlaintext();
  $("#hint-counter").textContent = `${state.hints_used} / ${state.max_hints}`;
  $("#game-score").textContent = state.score;
  popScore(-res.score_penalty);
  updateHUD();
}

function popScore(amount){
  const el = document.createElement("div");
  el.className = "score-pop";
  el.textContent = (amount>0?"+":"") + amount;
  el.style.color = amount>0 ? "var(--warning)" : "var(--danger)";
  const rect = $("#game-score").getBoundingClientRect();
  el.style.left = rect.left + "px";
  el.style.top = rect.top + "px";
  document.body.appendChild(el);
  setTimeout(()=>el.remove(), 1200);
}

function flashFeedback(msg, ok){
  const fb = $("#round-feedback");
  fb.classList.remove("d-none","correct","wrong");
  fb.classList.add(ok ? "correct" : "wrong");
  fb.innerHTML = msg;
}

async function submitAnswer(forced){
  const answer = forced !== undefined ? forced : $("#answer-input").value;
  const res = await api("/api/game/submit", {method:"POST", body:JSON.stringify({answer})});
  if(res.error){ alert(res.error); return; }
  if(res.correct){
    clearInterval(state.timerInterval);
    state.score = res.new_score;
    state.streak = res.streak;
    updateHUD();
    popScore(res.points_earned);
    flashFeedback(`
      <div class="d-flex justify-content-between align-items-start">
        <div>
          <div class="fw-bold text-success">\u2713 DECODED!</div>
          <div class="small mt-1"><strong>${res.plaintext}</strong></div>
          <div class="small text-muted mt-1">${res.cipher_key} \u2014 ${res.explanation}</div>
        </div>
        <div class="text-end">
          <div>+${res.points_earned} pts</div>
          <div class="small text-muted">Time +${res.time_bonus} \u00b7 Streak +${res.streak_bonus}</div>
        </div>
      </div>`, true);
    $("#game-score").textContent = state.score;
    setTimeout(async ()=>{
      if(res.game_over){
        await endGame();
      } else {
        await loadRound();
      }
    }, 2200);
  } else {
    state.lives = res.lives_remaining;
    state.streak = 0;
    updateHUD();
    flashFeedback(`<div class="text-danger">\u2717 ${res.message}</div>`, false);
    if(res.game_over){
      setTimeout(endGame, 1200);
    }
  }
}

async function endGame(){
  clearInterval(state.timerInterval);
  state.active = false;
  const res = await api("/api/game/end", {method:"POST", body:"{}"});
  if(res.error){ return; }
  $("#final-score").textContent = res.final_score;
  $("#final-rounds").textContent = res.rounds_completed;
  $("#final-streak").textContent = res.best_streak;
  $("#final-time").textContent = res.total_time + "s";
  $("#final-rank").textContent = res.leaderboard_rank ? "#"+res.leaderboard_rank : "\u2014";
  $("#pb-badge").classList.toggle("d-none", !res.personal_best);
  updateHUD();
  const modal = new bootstrap.Modal($("#overlay-gameover"));
  modal.show();
}

async function loadLeaderboard(){
  const res = await api("/api/leaderboard?limit=20");
  const tbody = $("#leaderboard-body");
  tbody.innerHTML = "";
  if(res.error || !res.entries){ return; }
  let entries = res.entries.slice();
  entries.sort((a,b)=>{
    const k = state.sortKey;
    const dir = state.sortDir === "desc" ? -1 : 1;
    return (a[k]>b[k]?1:a[k]<b[k]?-1:0)*dir;
  });
  entries.forEach((e,idx)=>{
    const row = document.createElement("tr");
    if(e.player_name === state.player_name) row.classList.add("self-row");
    row.innerHTML = `<td>${idx+1}</td><td><i class="bi bi-person-fill"></i> ${e.player_name}</td>
      <td class="fw-bold">${e.score}</td><td>${e.rounds}</td><td>\uD83D\uDD25 ${e.best_streak}</td><td>${e.date}</td>`;
    tbody.appendChild(row);
  });
}

// Sorting
$$(".leaderboard-table th.sortable").forEach(th=>{
  th.addEventListener("click", ()=>{
    const k = th.dataset.sort;
    if(state.sortKey === k) state.sortDir = state.sortDir === "desc" ? "asc" : "desc";
    else { state.sortKey = k; state.sortDir = "desc"; }
    loadLeaderboard();
  });
});

// Event wiring
$("#btn-start").addEventListener("click", startGame);
$("#player-name").addEventListener("keydown", e=>{ if(e.key==="Enter") startGame(); });
$("#btn-submit").addEventListener("click", ()=>submitAnswer());
$("#answer-input").addEventListener("keydown", e=>{ if(e.key==="Enter") submitAnswer(); });
$("#btn-hint").addEventListener("click", getHint);
$("#btn-leaderboard").addEventListener("click", async ()=>{ await loadLeaderboard(); show("#screen-leaderboard"); });
$("#btn-close-leaderboard").addEventListener("click", ()=>{
  if(state.active) show("#screen-game"); else show("#screen-landing");
});
$("#btn-play-again").addEventListener("click", async ()=>{
  bootstrap.Modal.getInstance($("#overlay-gameover")).hide();
  $("#player-name").value = state.player_name;
  await startGame();
});
$("#btn-view-lb").addEventListener("click", async ()=>{
  bootstrap.Modal.getInstance($("#overlay-gameover")).hide();
  await loadLeaderboard();
  show("#screen-leaderboard");
});
$("#btn-change-name").addEventListener("click", ()=>{
  bootstrap.Modal.getInstance($("#overlay-gameover")).hide();
  show("#screen-landing");
});

// Restore on visibility change
document.addEventListener("visibilitychange", async ()=>{
  if(!document.hidden && state.active){
    const res = await api("/api/game/state");
    if(res.active === false){ state.active=false; updateHUD(); show("#screen-landing"); }
  }
});

// On load, try to restore
(async ()=>{
  const res = await api("/api/game/state");
  if(res.active !== false && !res.error && res.round){
    state.active = true;
    state.player_name = res.player_name;
    state.score = res.score; state.streak = res.streak; state.lives = res.lives;
    state.round = res.round; state.totalRounds = res.total_rounds;
    state.cipher_type = res.cipher_type;
    state.ciphertext = res.ciphertext;
    state.plaintext_length = res.plaintext_length;
    state.max_hints = res.max_hints;
    state.hints_used = res.hints_used;
    state.time_limit = res.time_limit;
    state.revealed_positions = res.revealed_positions;
    state.revealed_letters = res.revealed_letters;
    state.difficulty = res.difficulty;
    state.plaintext_spaces = res.plaintext_spaces || [];
    setCipherBanner();
    renderCiphertext();
    renderPlaintext();
    $("#round-label").textContent = `${state.round} / ${state.totalRounds}`;
    $("#round-progress").style.width = (state.round/state.totalRounds*100) + "%";
    $("#game-score").textContent = state.score;
    $("#hint-counter").textContent = `${state.hints_used} / ${state.max_hints}`;
    updateHUD();
    startTimer();
    show("#screen-game");
  }
})();
"""

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)