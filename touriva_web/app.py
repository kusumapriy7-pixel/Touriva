"""
Touriva - AI Travel Planner
Flask backend
"""

import os, json, sqlite3, re, random, string
from datetime import datetime, timedelta
from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "touriva-secret-2024")

@app.template_filter('format_inr')
def format_inr_filter(value):
    try:
        return f"₹{int(value):,}"
    except Exception:
        return str(value)

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "touriva.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS saved_trips (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            destination TEXT NOT NULL, days INTEGER, budget REAL,
            travelers INTEGER, travel_type TEXT, interests TEXT,
            itinerary TEXT, created_at TEXT DEFAULT (datetime('now'))
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            booking_ref TEXT NOT NULL UNIQUE,
            destination TEXT NOT NULL, checkin TEXT NOT NULL, checkout TEXT NOT NULL,
            days INTEGER, travelers INTEGER, travel_type TEXT,
            room_type TEXT, bed_type TEXT, meal_plan TEXT, special_requests TEXT,
            guest_name TEXT, guest_email TEXT, guest_phone TEXT,
            budget REAL, interests TEXT, room_cost REAL, total_cost REAL,
            itinerary TEXT, status TEXT DEFAULT 'confirmed',
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)
    conn.commit()
    conn.close()

init_db()

def generate_booking_ref():
    year = datetime.now().year
    code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"TVR-{year}-{code}"

ROOM_PRICES = {
    "Budget / Hostel": 800, "Standard Hotel": 2500, "Deluxe Hotel": 4500,
    "Luxury Hotel": 9000, "Resort": 12000, "Boutique Stay": 5500,
    "Homestay": 1200, "Villa / Apartment": 7000,
}

# ── 20 curated destinations ────────────────────────────────────────────────
DESTINATIONS = [
    {"id":1,  "name":"Goa",          "country":"India",       "description":"Beaches, nightlife and water sports.",              "days":4, "budget":18000,  "image":"https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?w=600&q=80",  "tags":["Beach","Nightlife","Adventure"]},
    {"id":2,  "name":"Kerala",       "country":"India",       "description":"Backwaters, tea gardens and lush nature.",          "days":5, "budget":20000,  "image":"https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?w=600&q=80",  "tags":["Nature","Backwaters","Relaxation"]},
    {"id":3,  "name":"Jaipur",       "country":"India",       "description":"The Pink City — forts, palaces and bazaars.",       "days":3, "budget":14000,  "image":"https://images.unsplash.com/photo-1599661046289-e31897846e41?w=600&q=80",  "tags":["History","Culture","Architecture"]},
    {"id":4,  "name":"Manali",       "country":"India",       "description":"Snow peaks, river rafting and Himalayan adventure.","days":4, "budget":16000,  "image":"https://images.unsplash.com/photo-1626621341517-bbf3d9990a23?w=600&q=80", "tags":["Adventure","Mountains","Nature"]},
    {"id":5,  "name":"Varanasi",     "country":"India",       "description":"Ancient ghats, Ganges rituals and temple bells.",   "days":3, "budget":11000,  "image":"https://images.unsplash.com/photo-1561361058-c24cecae35ca?w=600&q=80",  "tags":["Spiritual","History","Culture"]},
    {"id":6,  "name":"Leh Ladakh",   "country":"India",       "description":"High-altitude deserts and Pangong Lake.",           "days":6, "budget":30000,  "image":"https://images.unsplash.com/photo-1558618047-f4e70e5b81e9?w=600&q=80",  "tags":["Adventure","Mountains","Spiritual"]},
    {"id":7,  "name":"Andaman",      "country":"India",       "description":"Crystal clear waters and coral reefs.",             "days":5, "budget":28000,  "image":"https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=600&q=80",  "tags":["Beach","Diving","Nature"]},
    {"id":8,  "name":"Udaipur",      "country":"India",       "description":"City of Lakes — palaces reflected in water.",       "days":3, "budget":13000,  "image":"https://images.unsplash.com/photo-1587474260584-136574528ed5?w=600&q=80",  "tags":["Romance","History","Culture"]},
    {"id":9,  "name":"Rishikesh",    "country":"India",       "description":"Yoga capital, river rafting and ashrams.",          "days":3, "budget":10000,  "image":"https://images.unsplash.com/photo-1591118865037-5fce36be0f68?w=600&q=80",  "tags":["Spiritual","Adventure","Nature"]},
    {"id":10, "name":"Agra",         "country":"India",       "description":"The Taj Mahal and Mughal grandeur.",                "days":2, "budget":9000,   "image":"https://images.unsplash.com/photo-1564507592333-c60657eea523?w=600&q=80",  "tags":["History","Architecture","Culture"]},
    {"id":11, "name":"Mysore",       "country":"India",       "description":"Royal palaces, silk sarees and sandalwood.",        "days":2, "budget":8000,   "image":"https://images.unsplash.com/photo-1570197571499-166b36435e9f?w=600&q=80",  "tags":["History","Culture","Architecture"]},
    {"id":12, "name":"Coorg",        "country":"India",       "description":"Coffee plantations and misty forests.",             "days":3, "budget":11000,  "image":"https://images.unsplash.com/photo-1455156218388-5e61b526818b?w=600&q=80",  "tags":["Nature","Hills","Relaxation"]},
    {"id":13, "name":"Dubai",        "country":"UAE",         "description":"Luxury shopping, Burj Khalifa and desert safaris.", "days":4, "budget":80000,  "image":"https://images.unsplash.com/photo-1512453979798-5ea266f8880c?w=600&q=80",  "tags":["Luxury","Shopping","Modern"]},
    {"id":14, "name":"Bali",         "country":"Indonesia",   "description":"Rice fields, Hindu temples and surf culture.",      "days":5, "budget":60000,  "image":"https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=600&q=80",  "tags":["Beach","Spiritual","Nature"]},
    {"id":15, "name":"Singapore",    "country":"Singapore",   "description":"Gardens by the Bay and Marina Bay Sands.",          "days":4, "budget":90000,  "image":"https://images.unsplash.com/photo-1565967511849-76a60a516170?w=600&q=80",  "tags":["Modern","Food","Shopping"]},
    {"id":16, "name":"Thailand",     "country":"Thailand",    "description":"Temples, street food and island beaches.",          "days":7, "budget":55000,  "image":"https://images.unsplash.com/photo-1508009603885-50cf7c579365?w=600&q=80",  "tags":["Beach","Food","Culture"]},
    {"id":17, "name":"Paris",        "country":"France",      "description":"Eiffel Tower, Louvre and world-class cuisine.",     "days":5, "budget":150000, "image":"https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=600&q=80",  "tags":["Romance","Art","Food"]},
    {"id":18, "name":"Tokyo",        "country":"Japan",       "description":"Neon temples, sushi and pop culture.",              "days":6, "budget":120000, "image":"https://images.unsplash.com/photo-1540959733332-eab4deabeeaf?w=600&q=80",  "tags":["Culture","Food","Technology"]},
    {"id":19, "name":"Maldives",     "country":"Maldives",    "description":"Overwater villas and turquoise lagoons.",           "days":4, "budget":200000, "image":"https://images.unsplash.com/photo-1573843981267-be1999ff37cd?w=600&q=80",  "tags":["Luxury","Beach","Relaxation"]},
    {"id":20, "name":"Switzerland",  "country":"Switzerland", "description":"Alps, luxury trains and clear lakes.",              "days":6, "budget":220000, "image":"https://images.unsplash.com/photo-1476610182048-b716b8518aae?w=600&q=80",  "tags":["Nature","Mountains","Luxury"]},
]

def fmt_inr(n):
    return f"₹{int(n):,}"

def is_demo():
    return not os.getenv("OPENAI_API_KEY", "").strip().startswith("sk-")

# ── Routes ─────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    # Only show 8 on homepage — clean grid
    return render_template("index.html", destinations=DESTINATIONS[:8], demo=is_demo())

@app.route("/destinations")
def destinations():
    q       = request.args.get("q", "").lower()
    tag     = request.args.get("tag", "")
    country = request.args.get("country", "")
    filtered = DESTINATIONS
    if q:
        filtered = [d for d in filtered if q in d["name"].lower() or q in d["country"].lower()]
    if tag:
        filtered = [d for d in filtered if tag in d["tags"]]
    if country:
        filtered = [d for d in filtered if d["country"] == country]
    countries = sorted(set(d["country"] for d in DESTINATIONS))
    all_tags  = sorted(set(t for d in DESTINATIONS for t in d["tags"]))
    return render_template(
        "destinations.html",
        destinations=filtered, total=len(DESTINATIONS), showing=len(filtered),
        countries=countries, all_tags=all_tags,
        q=q, tag=tag, country=country, fmt_inr=fmt_inr, demo=is_demo()
    )

@app.route("/plan", methods=["GET", "POST"])
def plan():
    prefill = request.args.get("destination", "")
    if request.method == "POST":
        data             = request.form
        destination      = data.get("destination", "").strip()
        days             = int(data.get("days", 3))
        budget           = float(data.get("budget", 15000))
        travelers        = int(data.get("travelers", 1))
        travel_type      = data.get("travel_type", "Solo")
        interests        = data.getlist("interests")
        room_type        = data.get("room_type", "Standard Hotel")
        bed_type         = data.get("bed_type", "Double Bed")
        meal_plan        = data.get("meal_plan", "Breakfast Included")
        checkin          = data.get("checkin", "")
        checkout         = data.get("checkout", "")
        # Auto-fill dates if user left them blank
        if not checkin:
            checkin  = datetime.today().strftime("%Y-%m-%d")
        if not checkout:
            base     = datetime.strptime(checkin, "%Y-%m-%d")
            checkout = (base + timedelta(days=days)).strftime("%Y-%m-%d")
        special_requests = data.get("special_requests", "").strip()
        guest_name       = data.get("guest_name", "").strip()
        guest_email      = data.get("guest_email", "").strip()
        guest_phone      = data.get("guest_phone", "").strip()

        price_per_night  = ROOM_PRICES.get(room_type, 2500)
        room_cost        = price_per_night * days * travelers
        total_cost       = budget + room_cost
        itinerary        = generate_itinerary(destination, days, budget, travelers, travel_type, interests)

        booking_ref = generate_booking_ref()
        conn = get_db()
        conn.execute("""
            INSERT INTO bookings
            (booking_ref,destination,checkin,checkout,days,travelers,travel_type,
             room_type,bed_type,meal_plan,special_requests,guest_name,guest_email,
             guest_phone,budget,interests,room_cost,total_cost,itinerary)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (booking_ref,destination,checkin,checkout,days,travelers,travel_type,
              room_type,bed_type,meal_plan,special_requests,guest_name,guest_email,
              guest_phone,budget,json.dumps(interests),room_cost,total_cost,json.dumps(itinerary)))
        conn.commit()
        conn.close()

        accommodation = {
            "room_type": room_type, "bed_type": bed_type, "meal_plan": meal_plan,
            "checkin": checkin, "checkout": checkout, "special_requests": special_requests,
            "price_per_night": price_per_night, "room_cost": room_cost,
            "guest_name": guest_name, "guest_email": guest_email, "guest_phone": guest_phone,
        }
        booking = {
            "ref": booking_ref, "destination": destination, "checkin": checkin,
            "checkout": checkout, "days": days, "travelers": travelers,
            "travel_type": travel_type, "room_type": room_type, "bed_type": bed_type,
            "meal_plan": meal_plan, "special_requests": special_requests,
            "guest_name": guest_name, "guest_email": guest_email, "guest_phone": guest_phone,
            "room_cost": room_cost, "total_cost": total_cost, "budget": budget, "interests": interests,
        }
        return render_template(
            "confirmation.html", booking=booking, itinerary=itinerary,
            accommodation=accommodation, destination=destination, days=days,
            budget=budget, travelers=travelers, travel_type=travel_type,
            interests=interests, fmt_inr=fmt_inr, demo=is_demo()
        )
    return render_template("plan.html", prefill=prefill, demo=is_demo())

@app.route("/book", methods=["POST"])
def book():
    data             = request.form
    destination      = data.get("destination", "")
    checkin          = data.get("checkin", "")
    checkout         = data.get("checkout", "")
    days             = int(data.get("days", 1))
    travelers        = int(data.get("travelers", 1))
    travel_type      = data.get("travel_type", "Solo")
    room_type        = data.get("room_type", "Standard Hotel")
    bed_type         = data.get("bed_type", "Double Bed")
    meal_plan        = data.get("meal_plan", "Breakfast Included")
    special_requests = data.get("special_requests", "")
    guest_name       = data.get("guest_name", "")
    guest_email      = data.get("guest_email", "")
    guest_phone      = data.get("guest_phone", "")
    budget           = float(data.get("budget", 0))
    interests        = data.get("interests", "[]")
    itinerary_json   = data.get("itinerary_json", "{}")
    room_cost        = float(data.get("room_cost", 0))
    total_cost       = float(data.get("total_cost", 0))
    booking_ref      = generate_booking_ref()

    conn = get_db()
    conn.execute("""
        INSERT INTO bookings
        (booking_ref,destination,checkin,checkout,days,travelers,travel_type,
         room_type,bed_type,meal_plan,special_requests,guest_name,guest_email,
         guest_phone,budget,interests,room_cost,total_cost,itinerary)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, (booking_ref,destination,checkin,checkout,days,travelers,travel_type,
          room_type,bed_type,meal_plan,special_requests,guest_name,guest_email,
          guest_phone,budget,interests,room_cost,total_cost,itinerary_json))
    conn.commit()
    conn.close()

    booking = {
        "ref": booking_ref, "destination": destination, "checkin": checkin,
        "checkout": checkout, "days": days, "travelers": travelers,
        "travel_type": travel_type, "room_type": room_type, "bed_type": bed_type,
        "meal_plan": meal_plan, "special_requests": special_requests,
        "guest_name": guest_name, "guest_email": guest_email, "guest_phone": guest_phone,
        "room_cost": room_cost, "total_cost": total_cost, "budget": budget,
    }
    return render_template("confirmation.html", booking=booking, fmt_inr=fmt_inr, demo=is_demo())

@app.route("/save-trip", methods=["POST"])
def save_trip():
    data = request.json
    conn = get_db()
    conn.execute(
        "INSERT INTO saved_trips (destination,days,budget,travelers,travel_type,interests,itinerary) VALUES (?,?,?,?,?,?,?)",
        (data["destination"],data["days"],data["budget"],data["travelers"],data["travel_type"],
         json.dumps(data.get("interests",[])),json.dumps(data.get("itinerary",{})))
    )
    conn.commit()
    conn.close()
    return jsonify({"status": "saved"})

@app.route("/saved-trips")
def saved_trips():
    conn  = get_db()
    trips = conn.execute("SELECT * FROM saved_trips ORDER BY created_at DESC").fetchall()
    conn.close()
    trips = [dict(t) for t in trips]
    for t in trips:
        t["interests"] = json.loads(t["interests"] or "[]")
        t["itinerary"] = json.loads(t["itinerary"] or "{}")
    return render_template("saved_trips.html", trips=trips, fmt_inr=fmt_inr, demo=is_demo())

@app.route("/delete-trip/<int:trip_id>", methods=["POST"])
def delete_trip(trip_id):
    conn = get_db()
    conn.execute("DELETE FROM saved_trips WHERE id=?", (trip_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("saved_trips"))

# ── AI / Demo itinerary ────────────────────────────────────────────────────

def generate_itinerary(destination, days, budget, travelers, travel_type, interests):
    api_key = os.getenv("OPENAI_API_KEY", "")
    if api_key.startswith("sk-"):
        return _openai_itinerary(destination, days, budget, travelers, travel_type, interests, api_key)
    return _demo_itinerary(destination, days, budget, travelers, travel_type, interests)

def _demo_itinerary(destination, days, budget, travelers, travel_type, interests):
    per_day  = budget / max(days, 1)
    schedule = []
    for day in range(1, days + 1):
        schedule.append({
            "day": day, "title": f"Day {day} in {destination}",
            "morning":   {"activity": f"Explore the highlights of {destination}", "place": f"{destination} City Centre", "duration": "2 hours", "cost": int(per_day * 0.15)},
            "afternoon": {"activity": "Visit a local landmark or museum",          "place": f"{destination} Heritage Site", "duration": "3 hours", "cost": int(per_day * 0.25)},
            "evening":   {"activity": "Dinner at a recommended local restaurant",  "place": f"{destination} Food Street",  "duration": "2 hours", "cost": int(per_day * 0.30)},
            "tips": ["Carry a reusable water bottle", "Book popular spots in advance", "Try local street food"]
        })
    total = budget
    return {
        "destination": destination, "days": days, "travelers": travelers,
        "travel_type": travel_type, "interests": interests, "is_demo": True,
        "schedule": schedule,
        "budget_breakdown": {
            "accommodation": int(total*0.35), "food": int(total*0.25),
            "transport": int(total*0.20), "activities": int(total*0.12),
            "shopping": int(total*0.05), "miscellaneous": int(total*0.03), "total": int(total)
        },
        "tips": [
            f"Best time to visit {destination} is October–March.",
            "Always carry cash for small vendors.",
            "Respect local customs and dress codes.",
            "Download offline maps before you travel.",
            "Keep copies of your travel documents."
        ],
        "restaurants": [
            {"name": f"The {destination} Kitchen", "cuisine": "Local",  "rating": 4.5, "price": "₹₹"},
            {"name": f"Spice Route {destination}", "cuisine": "Indian", "rating": 4.3, "price": "₹₹"},
            {"name": f"Cafe {destination}",        "cuisine": "Cafe",   "rating": 4.1, "price": "₹"},
        ],
        "map_url": f"https://www.google.com/maps/search/{destination.replace(' ','+')}+tourist+attractions"
    }

def _openai_itinerary(destination, days, budget, travelers, travel_type, interests, api_key):
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        prompt = f"""Create a detailed {days}-day itinerary for {destination}.
Budget: ₹{budget} for {travelers} traveler(s). Style: {travel_type}. Interests: {', '.join(interests) if interests else 'general sightseeing'}.
Return ONLY valid JSON:
{{"destination":"{destination}","days":{days},"travelers":{travelers},"travel_type":"{travel_type}","interests":{json.dumps(interests)},"is_demo":false,
"schedule":[{{"day":1,"title":"...","morning":{{"activity":"...","place":"...","duration":"2 hours","cost":500}},"afternoon":{{"activity":"...","place":"...","duration":"3 hours","cost":800}},"evening":{{"activity":"...","place":"...","duration":"2 hours","cost":600}},"tips":["tip1","tip2"]}}],
"budget_breakdown":{{"accommodation":500,"food":300,"transport":200,"activities":150,"shopping":100,"miscellaneous":50,"total":{int(budget)}}},"tips":["tip1","tip2","tip3","tip4","tip5"],"restaurants":[{{"name":"...","cuisine":"...","rating":4.5,"price":"₹₹"}}],"map_url":"https://www.google.com/maps/search/{destination.replace(' ','+')}+tourist+attractions"}}"""
        resp = client.chat.completions.create(model="gpt-3.5-turbo", messages=[{"role":"user","content":prompt}], temperature=0.7, max_tokens=3000)
        raw  = re.sub(r"^```[a-z]*\n?","",resp.choices[0].message.content.strip())
        raw  = re.sub(r"\n?```$","",raw)
        data = json.loads(raw)
        data["is_demo"] = False
        return data
    except Exception as e:
        result = _demo_itinerary(destination, days, budget, travelers, travel_type, interests)
        result["error"] = str(e)
        return result

if __name__ == "__main__":
    app.run(debug=True, port=5000)
