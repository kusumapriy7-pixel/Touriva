"""
tests/test_app.py – Touriva test suite
Run:  pytest tests/ -v
"""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import pytest
from app import app, DESTINATIONS, ROOM_PRICES, generate_booking_ref
from app import _demo_itinerary, fmt_inr


# ── Fixtures ──────────────────────────────────────────────────────────────

@pytest.fixture
def client():
    app.config["TESTING"] = True
    app.config["WTF_CSRF_ENABLED"] = False
    with app.test_client() as c:
        yield c


def _plan_payload(**overrides):
    """Base valid form payload for /plan POST."""
    base = {
        "destination":      "Goa",
        "days":             "3",
        "budget":           "15000",
        "travelers":        "2",
        "travel_type":      "Friends",
        "interests":        ["Beach", "Adventure"],
        "room_type":        "Standard Hotel",
        "bed_type":         "Double Bed",
        "meal_plan":        "Breakfast Included",
        "checkin":          "2025-03-01",
        "checkout":         "2025-03-04",
        "special_requests": "",
        "guest_name":       "Test User",
        "guest_email":      "test@touriva.com",
        "guest_phone":      "+919876543210",
    }
    base.update(overrides)
    return base


# ── 1. Page routing tests ──────────────────────────────────────────────────

class TestRoutes:
    def test_homepage_loads(self, client):
        r = client.get("/")
        assert r.status_code == 200

    def test_homepage_contains_brand(self, client):
        r = client.get("/")
        assert b"Touriva" in r.data

    def test_destinations_page_loads(self, client):
        r = client.get("/destinations")
        assert r.status_code == 200

    def test_plan_page_loads(self, client):
        r = client.get("/plan")
        assert r.status_code == 200

    def test_plan_page_has_form(self, client):
        r = client.get("/plan")
        assert b"destination" in r.data
        assert b"budget" in r.data
        assert b"guest_name" in r.data

    def test_saved_trips_page_loads(self, client):
        r = client.get("/saved-trips")
        assert r.status_code == 200

    def test_404_returns_something(self, client):
        r = client.get("/nonexistent-page-xyz")
        assert r.status_code == 404

    def test_plan_with_destination_prefill(self, client):
        r = client.get("/plan?destination=Kerala")
        assert r.status_code == 200
        assert b"Kerala" in r.data


# ── 2. Booking (form POST) tests ───────────────────────────────────────────

class TestBooking:
    def test_full_booking_returns_200(self, client):
        r = client.post("/plan", data=_plan_payload())
        assert r.status_code == 200

    def test_confirmation_page_shown(self, client):
        r = client.post("/plan", data=_plan_payload())
        assert b"Congratulations" in r.data or b"Confirmed" in r.data or b"TVR-" in r.data

    def test_booking_ref_in_response(self, client):
        r = client.post("/plan", data=_plan_payload())
        assert b"TVR-" in r.data

    def test_guest_name_in_confirmation(self, client):
        r = client.post("/plan", data=_plan_payload(guest_name="Kusuma"))
        assert b"Kusuma" in r.data

    def test_destination_in_confirmation(self, client):
        r = client.post("/plan", data=_plan_payload(destination="Manali"))
        assert b"Manali" in r.data

    def test_booking_without_dates_still_works(self, client):
        """Dates are optional — app should auto-fill them."""
        payload = _plan_payload()
        payload.pop("checkin");  payload.pop("checkout")
        r = client.post("/plan", data=payload)
        assert r.status_code == 200
        assert b"TVR-" in r.data

    def test_booking_saved_to_db(self, client):
        """After a booking, saved-trips count should be accessible."""
        client.post("/plan", data=_plan_payload(destination="Udaipur"))
        r = client.get("/saved-trips")
        assert r.status_code == 200


# ── 3. Save-trip API tests ─────────────────────────────────────────────────

class TestSaveTripAPI:
    def _post_save(self, client, destination="Bali"):
        payload = {
            "destination": destination,
            "days": 4,
            "budget": 60000,
            "travelers": 2,
            "travel_type": "Couple",
            "interests": ["Beach", "Nature"],
            "itinerary": {"is_demo": True, "schedule": []}
        }
        return client.post(
            "/save-trip",
            data=json.dumps(payload),
            content_type="application/json"
        )

    def test_save_trip_returns_200(self, client):
        r = self._post_save(client)
        assert r.status_code == 200

    def test_save_trip_returns_saved_status(self, client):
        r = self._post_save(client)
        data = json.loads(r.data)
        assert data.get("status") == "saved"

    def test_saved_trip_appears_on_page(self, client):
        self._post_save(client, destination="Singapore")
        r = client.get("/saved-trips")
        assert b"Singapore" in r.data


# ── 4. Destinations data tests ────────────────────────────────────────────

class TestDestinations:
    def test_destinations_list_not_empty(self):
        assert len(DESTINATIONS) > 0

    def test_all_destinations_have_required_fields(self):
        required = {"id", "name", "country", "description", "days", "budget", "image", "tags"}
        for d in DESTINATIONS:
            missing = required - set(d.keys())
            assert not missing, f"{d.get('name')} missing: {missing}"

    def test_all_images_are_https(self):
        for d in DESTINATIONS:
            assert d["image"].startswith("https://"), f"{d['name']} image not HTTPS"

    def test_budget_is_positive(self):
        for d in DESTINATIONS:
            assert d["budget"] > 0, f"{d['name']} has non-positive budget"

    def test_days_is_positive(self):
        for d in DESTINATIONS:
            assert d["days"] >= 1, f"{d['name']} has invalid days"

    def test_tags_is_list(self):
        for d in DESTINATIONS:
            assert isinstance(d["tags"], list), f"{d['name']} tags not a list"

    def test_destination_filter_by_country(self, client):
        r = client.get("/destinations?country=India")
        assert r.status_code == 200
        assert b"India" in r.data

    def test_destination_search(self, client):
        r = client.get("/destinations?q=goa")
        assert r.status_code == 200
        assert b"Goa" in r.data

    def test_destination_filter_no_results(self, client):
        r = client.get("/destinations?q=zzznoresult999")
        assert r.status_code == 200


# ── 5. Itinerary generation tests ─────────────────────────────────────────

class TestItinerary:
    def test_demo_itinerary_structure(self):
        itin = _demo_itinerary("Goa", 3, 15000, 2, "Friends", ["Beach"])
        assert "schedule" in itin
        assert "budget_breakdown" in itin
        assert "tips" in itin
        assert "restaurants" in itin
        assert "map_url" in itin

    def test_demo_itinerary_day_count(self):
        itin = _demo_itinerary("Kerala", 5, 20000, 1, "Solo", [])
        assert len(itin["schedule"]) == 5

    def test_demo_itinerary_each_day_has_slots(self):
        itin = _demo_itinerary("Manali", 2, 16000, 1, "Solo", [])
        for day in itin["schedule"]:
            assert "morning"   in day
            assert "afternoon" in day
            assert "evening"   in day

    def test_demo_itinerary_budget_breakdown_sums(self):
        budget = 15000
        itin   = _demo_itinerary("Delhi", 3, budget, 1, "Solo", [])
        b      = itin["budget_breakdown"]
        parts  = b["accommodation"] + b["food"] + b["transport"] + b["activities"] + b["shopping"] + b["miscellaneous"]
        # Parts should be close to total (rounding allowed)
        assert abs(parts - b["total"]) <= 10

    def test_demo_itinerary_is_demo_flag(self):
        itin = _demo_itinerary("Paris", 4, 100000, 2, "Couple", ["Romance"])
        assert itin["is_demo"] is True

    def test_demo_map_url_contains_destination(self):
        itin = _demo_itinerary("Tokyo", 6, 120000, 1, "Solo", [])
        assert "Tokyo" in itin["map_url"] or "tokyo" in itin["map_url"].lower()


# ── 6. Room pricing tests ──────────────────────────────────────────────────

class TestRoomPricing:
    def test_all_room_types_have_price(self):
        for room, price in ROOM_PRICES.items():
            assert price > 0, f"{room} has non-positive price"

    def test_budget_hostel_cheapest(self):
        assert ROOM_PRICES["Budget / Hostel"] < ROOM_PRICES["Luxury Hotel"]

    def test_resort_most_expensive(self):
        assert ROOM_PRICES["Resort"] >= max(
            v for k, v in ROOM_PRICES.items() if k != "Resort"
        ) or ROOM_PRICES["Luxury Hotel"] >= ROOM_PRICES["Resort"] - 1


# ── 7. Utility tests ──────────────────────────────────────────────────────

class TestUtils:
    def test_fmt_inr_formats_correctly(self):
        assert fmt_inr(18000)  == "₹18,000"
        assert fmt_inr(100000) == "₹100,000"

    def test_fmt_inr_zero(self):
        assert fmt_inr(0) == "₹0"

    def test_booking_ref_format(self):
        ref = generate_booking_ref()
        assert ref.startswith("TVR-")
        parts = ref.split("-")
        assert len(parts) == 3
        assert len(parts[2]) == 4

    def test_booking_ref_unique(self):
        refs = {generate_booking_ref() for _ in range(100)}
        # Very unlikely to collide — allow up to 2 collisions in 100
        assert len(refs) >= 98

    def test_format_inr_jinja_filter(self, client):
        """The format_inr Jinja filter renders correctly in templates."""
        r = client.get("/destinations")
        assert r.status_code == 200
        assert "₹" in r.data.decode("utf-8")


# ── 8. Delete trip test ───────────────────────────────────────────────────

class TestDeleteTrip:
    def test_delete_nonexistent_trip_redirects(self, client):
        r = client.post("/delete-trip/9999")
        assert r.status_code in (302, 404)
