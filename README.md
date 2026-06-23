# 🔐 CipherSprint

> *Race the clock. Break the code. Rule the leaderboard.*

---

## 📖 About

CipherSprint is a fast-paced browser word game where players decode scrambled messages encrypted with increasingly tricky classical ciphers — Caesar, Atbash, Vigenère, and Rail Fence. Each round drip-feeds you the cryptic phrase letter-by-letter as timed hints, keeping the pressure on until the very last second. A live leaderboard tracks your best decode streaks and fastest times, so every run counts.

---

## ✨ Features

- 🔡 **Four classical ciphers** — Caesar, Atbash, Vigenère, and Rail Fence, each harder than the last
- ⏱️ **Race against the clock** — every second you wait costs you points
- 💡 **Progressive hint system** — letters reveal themselves one by one to help you crack the code
- 🏆 **Live leaderboard** — compete for the top spot with best streaks and fastest decode times
- 🔥 **Streak tracking** — chain correct decodes together for score multipliers
- 🌐 **Runs in the browser** — no install needed for players, just open and play
- 🧠 **Session-based gameplay** — your progress is preserved across rounds via server-side sessions

---

## 🚀 Installation & Running

> **Prerequisites:** Python 3.9+ and `pip`

```bash
# 1. Clone the repository
git clone https://github.com/sami-23/CipherSprint.git
cd CipherSprint

# 2. (Recommended) Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start the server
python server.py
```

Then open your browser and navigate to:

```
http://localhost:5000
```

You should see:
```
Server started OK on :5000
```

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Language** | Python 3.9+ | Core application logic & cipher engine |
| **Web Framework** | Flask 3.0.3 | Routing, templating, REST API |
| **Session Management** | Flask-Session 0.8.0 | Server-side filesystem sessions |
| **Ciphers** | Custom Python | Caesar, Atbash, Vigenère, Rail Fence |
| **Frontend** | HTML / CSS / JS | In-browser game UI (served via Flask) |

---

## 📸 Screenshot

![Screenshot](screenshot.png)

---

## 🙌 Credits

Built by **Sami Malik** using **Claude** (Anthropic) + **GPT-4o** (OpenAI) via [Project Factory](https://github.com/sami-23)