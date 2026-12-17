# ✈️ TravelMate AI – Intelligent Travel Planning Assistant

A Python desktop application that helps you plan trips using AI-generated itineraries, budget tracking, destination guides and PDF export.

---

## 📌 Problem Statement

Planning a trip involves juggling many things at once — finding attractions, estimating costs, choosing restaurants, mapping routes and keeping track of a budget. TravelMate AI brings all of that into one desktop application with AI-powered itinerary generation.

---

## ✨ Features

- **AI Itinerary Generator** — Day-by-day travel plans powered by OpenAI
- **Trip Planner Form** — Enter destination, dates, budget, interests and preferences
- **Budget Manager** — Estimate and track expenses by category
- **Destination Explorer** — Discover attractions, restaurants and landmarks
- **Interactive Maps** — Open locations directly in Google Maps
- **Saved Trips** — Store and manage trips in a local SQLite database
- **PDF Export** — Generate a professional travel itinerary PDF

---

## 🛠️ Technology Stack

| Technology       | Purpose                          |
|-----------------|----------------------------------|
| Python 3.11      | Main programming language        |
| PySide6          | Desktop GUI framework            |
| SQLite           | Local trip storage               |
| OpenAI API       | AI itinerary generation          |
| Google Maps API  | Location and map features        |
| ReportLab        | PDF generation                   |
| python-dotenv    | Secure API key management        |
| Pytest           | Automated testing                |

---

## 📁 Project Structure

```
TravelMate-AI/
├── main.py                  # Entry point
├── requirements.txt         # Python dependencies
├── .env.example             # API key template
├── .gitignore
├── README.md
├── app/
│   ├── ui/                  # All screens
│   │   ├── main_window.py   # Sidebar + navigation
│   │   ├── dashboard.py     # Home screen
│   │   ├── trip_planner.py  # Trip creation form
│   │   ├── itinerary.py     # AI-generated plan view
│   │   ├── saved_trips.py   # Manage saved trips
│   │   └── settings.py      # App settings
│   ├── services/            # External API integrations
│   │   ├── ai_service.py    # OpenAI
│   │   ├── places_service.py# Google Places
│   │   ├── maps_service.py  # Google Maps
│   │   └── budget_service.py# Budget calculations
│   ├── database/            # SQLite layer
│   │   ├── db.py
│   │   └── trip_repository.py
│   └── utils/               # Shared helpers
│       ├── validators.py
│       └── pdf_export.py
├── tests/                   # Automated tests
├── assets/images/           # Icons and images
└── data/                    # SQLite database file
```

---

## ⚙️ Installation

### 1. Install Python 3.11

Download from https://www.python.org/downloads/  
**Important:** Check "Add python.exe to PATH" during installation.

### 2. Clone the repository

```bash
git clone https://github.com/yourusername/TravelMate-AI.git
cd TravelMate-AI
```

### 3. Create a virtual environment

```bash
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate   # macOS / Linux
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure API keys

```bash
copy .env.example .env     # Windows
cp .env.example .env       # macOS / Linux
```

Edit `.env` and add your API keys.

### 6. Run the application

```bash
python main.py
```

---

## 🔑 API Configuration

| Variable             | Where to get it                              |
|---------------------|----------------------------------------------|
| `OPENAI_API_KEY`     | https://platform.openai.com/api-keys        |
| `GOOGLE_MAPS_API_KEY`| https://console.cloud.google.com/           |

The application works without API keys — it will show clear messages where live data would appear.

---

## 🧪 Running Tests

```bash
pytest tests/ -v
```

---

## 🚀 Future Enhancements

- Offline map support
- Multi-language support
- Flight and hotel price integration
- Trip sharing and collaboration
- Mobile companion app

---

## 📄 Licence

MIT Licence — free to use, modify and distribute.
