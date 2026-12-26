# ✈️ Touriva – AI Travel Planner

> Explore More. Plan Smarter.

A full-stack Python web application that helps you plan personalised trips with AI-generated itineraries, budget tracking, accommodation booking, destination guides and a booking confirmation system.

---

## 🖼️ Screenshots

| Home | Plan a Trip | Booking Confirmed |
|------|------------|-------------------|
| Hero search + destination cards | 3-step form with room selection | Congratulations page with booking ref |

---

## ✨ Features

| Feature | Detail |
|---------|--------|
| 🤖 AI Itineraries | Day-by-day plans via OpenAI (falls back to demo mode) |
| 🗺️ 20 Destinations | India + international, with real Unsplash photos |
| 🏨 Room Booking | 8 room types, check-in/out, meal plan, guest details |
| 🎉 Booking Confirmation | Unique reference (TVR-YYYY-XXXX), cost summary |
| 💰 Budget Tracker | Category-wise breakdown, over-budget warning |
| 💾 Saved Trips | SQLite-backed, persists across sessions |
| 🗺️ Maps | One-click Google Maps links for every destination |
| 🔍 Explore Page | Filter by country, interest tag, search |
| 📄 PDF Export | Print-friendly itinerary page |
| ⚡ Demo Mode | Fully functional without any API key |

---

## 🛠️ Technology Stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.11+ |
| Web Framework | Flask 3.x |
| Frontend | Jinja2 templates + vanilla CSS/JS |
| Database | SQLite (via Python `sqlite3`) |
| AI | OpenAI API (optional) |
| Styling | Custom CSS — pastel light theme |
| Deployment | Gunicorn + Render / Railway |
| Testing | Pytest — 42 tests |

---

## 📁 Project Structure

```
touriva_web/              ← Main application (run this)
├── app.py                ← Flask app, routes, DB, AI logic
├── run.py                ← Local dev server launcher
├── wsgi.py               ← Production Gunicorn entry point
├── requirements.txt      ← Python dependencies
├── Procfile              ← Render / Railway deploy config
├── render.yaml           ← Render.com configuration
├── .env.example          ← Environment variable template
│
├── templates/            ← Jinja2 HTML templates
│   ├── base.html         ← Navbar + footer layout
│   ├── index.html        ← Home page
│   ├── plan.html         ← 3-step trip planning form
│   ├── itinerary.html    ← AI-generated day plan
│   ├── confirmation.html ← Booking confirmed page
│   ├── destinations.html ← Browse all destinations
│   └── saved_trips.html  ← Manage saved trips
│
├── static/
│   ├── css/style.css     ← Full pastel theme stylesheet
│   └── js/main.js        ← Minimal JS helpers
│
├── data/
│   └── touriva.db        ← SQLite database (auto-created)
│
└── tests/
    └── test_app.py       ← 42 automated tests
```

---

## ⚙️ Installation

### Prerequisites
- Python 3.11 or higher
- pip

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/touriva.git
cd touriva
```

### 2. Create and activate a virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
cd touriva_web
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
# Windows
copy .env.example .env

# macOS / Linux
cp .env.example .env
```

Open `.env` and set your values:

```env
SECRET_KEY=any-long-random-string
FLASK_ENV=development
FLASK_DEBUG=1

# Optional — leave blank to use Demo Mode
OPENAI_API_KEY=sk-...
GOOGLE_MAPS_API_KEY=AIza...
```

### 5. Start the application

```bash
python run.py
```

Open your browser at: **http://127.0.0.1:5000**

---

## 🧪 Running Tests

```bash
cd touriva_web
python -m pytest tests/ -v
```

**Expected output:** `42 passed in ~0.5s`

Test coverage:
- Page routing (8 tests)
- Booking flow (7 tests)
- Save-trip API (3 tests)
- Destination data integrity (9 tests)
- Itinerary generation (6 tests)
- Room pricing logic (3 tests)
- Utility functions (5 tests)
- Delete trip (1 test)

---

## 🔑 API Keys

| Key | Required | Purpose | Get it |
|-----|----------|---------|--------|
| `OPENAI_API_KEY` | Optional | Real AI itineraries | [platform.openai.com](https://platform.openai.com/api-keys) |
| `GOOGLE_MAPS_API_KEY` | Optional | Enhanced maps | [console.cloud.google.com](https://console.cloud.google.com/) |

**Without any API key:** the app runs in Demo Mode — all features work with sample data.

---

## 🚀 Deployment (Render.com – Free Tier)

1. Push this repository to GitHub
2. Go to [render.com](https://render.com) → **New Web Service**
3. Connect your GitHub repository
4. Set **Root Directory** to `touriva_web`
5. Set **Build Command**: `pip install -r requirements.txt`
6. Set **Start Command**: `gunicorn wsgi:application --bind 0.0.0.0:$PORT`
7. Add environment variables: `SECRET_KEY`, `OPENAI_API_KEY` (optional)
8. Deploy → get your public URL

Alternatively use the included `render.yaml` for one-click deploy.

---

## 📜 Exact Commands Summary

```bash
# Install
cd touriva_web
pip install -r requirements.txt

# Configure
copy .env.example .env     # then edit .env

# Run
python run.py              # → http://127.0.0.1:5000

# Test
python -m pytest tests/ -v

# Production (Gunicorn)
gunicorn wsgi:application --bind 0.0.0.0:5000
```

---

## 🔮 Future Enhancements

- Real-time flight and hotel price lookup
- User accounts and login
- Multi-language support (Hindi, Tamil, Telugu)
- WhatsApp booking confirmation
- Mobile app (React Native)

---

## 📄 Licence

MIT — free to use, modify and deploy.

---

*Built with ❤️ using Python + Flask*
