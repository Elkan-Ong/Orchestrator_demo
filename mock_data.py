"""
Mock travel data — simulates what would be returned by real booking APIs
(flights, hotels, attraction guides, restaurant databases).

In production these would be live calls to Skyscanner, Booking.com,
Google Places, Yelp, etc.  Here we use static dicts keyed by destination.
"""

from __future__ import annotations

# ─────────────────────────────────────────────────────────────────────────────
# TRANSPORT OPTIONS  (origin → destination)
# ─────────────────────────────────────────────────────────────────────────────

TRANSPORT_OPTIONS: dict = {
    "paris": {
        "london": [
            {
                "mode": "Eurostar",
                "provider": "Eurostar",
                "departure": "08:01",
                "arrival": "11:15",
                "duration_hours": 2.25,
                "price_per_person": 89,
                "comfort_level": "high",
                "notes": "Departs from St. Pancras International, arrives at Gare du Nord.",
            },
            {
                "mode": "Eurostar",
                "provider": "Eurostar",
                "departure": "10:01",
                "arrival": "13:15",
                "duration_hours": 2.25,
                "price_per_person": 115,
                "comfort_level": "high",
                "notes": "Flexible ticket — fully refundable. Business Premier class available.",
            },
            {
                "mode": "Flight",
                "provider": "EasyJet",
                "departure": "07:30",
                "arrival": "09:55",
                "duration_hours": 1.42,
                "price_per_person": 72,
                "comfort_level": "medium",
                "notes": "Gatwick → CDG. Add city transfer cost (~€12 each way).",
            },
            {
                "mode": "Flight",
                "provider": "British Airways",
                "departure": "09:00",
                "arrival": "11:35",
                "duration_hours": 1.58,
                "price_per_person": 148,
                "comfort_level": "high",
                "notes": "Heathrow T5 → CDG. Includes 23kg baggage.",
            },
            {
                "mode": "Flight",
                "provider": "Ryanair",
                "departure": "06:00",
                "arrival": "08:30",
                "duration_hours": 1.5,
                "price_per_person": 48,
                "comfort_level": "low",
                "notes": "Stansted → Beauvais. Add bus transfer to central Paris (~1.5 hrs, €17).",
            },
        ],
    },
}

# ─────────────────────────────────────────────────────────────────────────────
# HOTEL OPTIONS
# ─────────────────────────────────────────────────────────────────────────────

HOTELS: dict = {
    "paris": [
        {
            "name": "Hôtel du Petit Louvre",
            "neighborhood": "Le Marais",
            "price_per_night": 98,
            "rating": 4.3,
            "amenities": ["WiFi", "Air conditioning", "24hr reception", "Luggage storage"],
            "breakfast_included": False,
            "breakfast_surcharge": 14,
            "city_tax_per_night": 3.0,
            "notes": "Boutique hotel on Rue du Temple. 5-min walk to Place des Vosges.",
        },
        {
            "name": "Montmartre Artists' Residence",
            "neighborhood": "Montmartre",
            "price_per_night": 74,
            "rating": 4.1,
            "amenities": ["WiFi", "Rooftop terrace", "On-site café"],
            "breakfast_included": True,
            "breakfast_surcharge": 0,
            "city_tax_per_night": 3.0,
            "notes": "Charming pension with Sacré-Cœur views. Breakfast in rooftop café included.",
        },
        {
            "name": "Hôtel Saint-Germain Classic",
            "neighborhood": "Saint-Germain-des-Prés",
            "price_per_night": 132,
            "rating": 4.5,
            "amenities": ["WiFi", "Concierge", "Bar", "Air conditioning", "Espresso machine"],
            "breakfast_included": False,
            "breakfast_surcharge": 18,
            "city_tax_per_night": 3.0,
            "notes": "Steps from Café de Flore and Musée d'Orsay. Stylish 18th-century building.",
        },
        {
            "name": "Latin Quarter Budget Inn",
            "neighborhood": "Quartier Latin",
            "price_per_night": 48,
            "rating": 3.8,
            "amenities": ["WiFi", "Shared kitchen", "Locker storage"],
            "breakfast_included": True,
            "breakfast_surcharge": 0,
            "city_tax_per_night": 1.88,
            "notes": "No-frills but central. Popular with backpackers. Close to the Sorbonne.",
        },
        {
            "name": "Grand Opéra Prestige",
            "neighborhood": "Opéra",
            "price_per_night": 165,
            "rating": 4.7,
            "amenities": ["WiFi", "Spa", "Restaurant", "Bar", "Concierge", "Room service"],
            "breakfast_included": False,
            "breakfast_surcharge": 28,
            "city_tax_per_night": 3.0,
            "notes": "Four-star near Palais Garnier. Perfect for a luxury weekend.",
        },
    ],
}

# ─────────────────────────────────────────────────────────────────────────────
# ATTRACTIONS & RESTAURANTS  (by neighbourhood)
# ─────────────────────────────────────────────────────────────────────────────

CITY_GUIDE: dict = {
    "paris": {
        "Le Marais": {
            "character": (
                "Historic Jewish quarter turned trendy cultural hub. "
                "Medieval architecture, cutting-edge galleries, great street food."
            ),
            "vibe_tags": ["art", "history", "foodie", "shopping", "LGBTQ+"],
            "sights": [
                {
                    "name": "Place des Vosges",
                    "type": "historic square",
                    "entry_fee_eur": 0,
                    "recommended_duration_hrs": 1.0,
                    "vibes": ["history", "photography", "relaxed"],
                    "tip": "Arrive early to beat crowds. Perfect for a morning stroll.",
                },
                {
                    "name": "Musée Picasso",
                    "type": "art museum",
                    "entry_fee_eur": 14,
                    "recommended_duration_hrs": 2.0,
                    "vibes": ["art", "culture"],
                    "tip": "Book online to skip queues.",
                },
                {
                    "name": "Centre Pompidou",
                    "type": "modern art museum",
                    "entry_fee_eur": 15,
                    "recommended_duration_hrs": 2.5,
                    "vibes": ["art", "architecture", "modern"],
                    "tip": "Rooftop terrace has free panoramic views even without a ticket.",
                },
                {
                    "name": "Le Pletzl (Jewish Quarter)",
                    "type": "neighbourhood walk",
                    "entry_fee_eur": 0,
                    "recommended_duration_hrs": 1.5,
                    "vibes": ["history", "foodie", "culture"],
                    "tip": "Visit Rue des Rosiers for authentic falafel.",
                },
            ],
            "restaurants": [
                {
                    "name": "L'As du Fallafel",
                    "cuisine": "Middle Eastern street food",
                    "avg_cost_per_person_eur": 8,
                    "must_try": True,
                    "vibes": ["foodie", "budget", "local"],
                    "tip": "Queue outside — worth every minute. Cash only.",
                },
                {
                    "name": "Breizh Café",
                    "cuisine": "Breton crêperie",
                    "avg_cost_per_person_eur": 22,
                    "must_try": True,
                    "vibes": ["foodie", "local", "lunch"],
                    "tip": "Buckwheat galettes with artisan cider. Book ahead for dinner.",
                },
                {
                    "name": "Café des Musées",
                    "cuisine": "French bistro",
                    "avg_cost_per_person_eur": 30,
                    "must_try": False,
                    "vibes": ["relaxed", "local", "dinner"],
                    "tip": "Classic steak-frites in an unfussy neighbourhood bistro.",
                },
            ],
        },
        "Montmartre": {
            "character": (
                "Bohemian hilltop village with sweeping Paris views, "
                "artists' studios, and the iconic Sacré-Cœur."
            ),
            "vibe_tags": ["art", "romance", "views", "history", "bohemian"],
            "sights": [
                {
                    "name": "Sacré-Cœur Basilica",
                    "type": "religious landmark & viewpoint",
                    "entry_fee_eur": 0,
                    "recommended_duration_hrs": 1.5,
                    "vibes": ["history", "views", "photography", "romance"],
                    "tip": "Climb the dome for the best 360° view in Paris (€8 extra).",
                },
                {
                    "name": "Place du Tertre",
                    "type": "artists' square",
                    "entry_fee_eur": 0,
                    "recommended_duration_hrs": 1.0,
                    "vibes": ["art", "photography", "history"],
                    "tip": "Watch live portrait artists — politely decline if you don't want one drawn.",
                },
                {
                    "name": "Musée de Montmartre",
                    "type": "local history museum",
                    "entry_fee_eur": 12,
                    "recommended_duration_hrs": 1.5,
                    "vibes": ["art", "history", "culture"],
                    "tip": "Renoir painted here. Gardens have lovely vineyard views.",
                },
                {
                    "name": "Moulin Rouge (exterior)",
                    "type": "iconic landmark",
                    "entry_fee_eur": 0,
                    "recommended_duration_hrs": 0.5,
                    "vibes": ["history", "nightlife", "photography"],
                    "tip": "Best at dusk when the neon windmill lights up.",
                },
            ],
            "restaurants": [
                {
                    "name": "Le Grenier à Pain",
                    "cuisine": "bakery / breakfast café",
                    "avg_cost_per_person_eur": 11,
                    "must_try": True,
                    "vibes": ["local", "breakfast", "foodie"],
                    "tip": "Award-winning baguette. Get there before 9am or queue.",
                },
                {
                    "name": "La Maison Rose",
                    "cuisine": "French bistro",
                    "avg_cost_per_person_eur": 38,
                    "must_try": True,
                    "vibes": ["romance", "photography", "dinner"],
                    "tip": "The pink exterior is iconic. Book the corner table.",
                },
                {
                    "name": "Chez Plumeau",
                    "cuisine": "classic French",
                    "avg_cost_per_person_eur": 42,
                    "must_try": False,
                    "vibes": ["romance", "foodie", "dinner"],
                    "tip": "Lovely terrace overlooking Place du Calvaire.",
                },
            ],
        },
        "Louvre & Tuileries": {
            "character": (
                "Grand royal heritage — monumental museums, manicured gardens, "
                "and the iconic glass pyramid."
            ),
            "vibe_tags": ["art", "history", "culture", "luxury", "iconic"],
            "sights": [
                {
                    "name": "Louvre Museum",
                    "type": "world's largest art museum",
                    "entry_fee_eur": 22,
                    "recommended_duration_hrs": 4.0,
                    "vibes": ["art", "history", "culture", "iconic"],
                    "tip": "Book timed-entry online. Focus on one wing per visit — don't try to see everything.",
                },
                {
                    "name": "Tuileries Garden",
                    "type": "formal garden",
                    "entry_fee_eur": 0,
                    "recommended_duration_hrs": 1.5,
                    "vibes": ["relaxed", "photography", "picnic", "romance"],
                    "tip": "Perfect for a post-Louvre picnic. Rent a toy sailboat at the pond.",
                },
                {
                    "name": "Palais Royal Gardens",
                    "type": "arcaded garden",
                    "entry_fee_eur": 0,
                    "recommended_duration_hrs": 0.75,
                    "vibes": ["relaxed", "history", "photography"],
                    "tip": "Daniel Buren's striped columns are a great photo op.",
                },
            ],
            "restaurants": [
                {
                    "name": "Café Marly",
                    "cuisine": "French brasserie",
                    "avg_cost_per_person_eur": 48,
                    "must_try": True,
                    "vibes": ["luxury", "romance", "views", "special occasion"],
                    "tip": "Sits inside the Louvre colonnade. Book well in advance.",
                },
                {
                    "name": "Angelina",
                    "cuisine": "tea room / patisserie",
                    "avg_cost_per_person_eur": 22,
                    "must_try": True,
                    "vibes": ["luxury", "foodie", "sweet", "afternoon tea"],
                    "tip": "Famous for thick hot chocolate. Queue early morning or pre-book.",
                },
            ],
        },
        "Eiffel Tower & Champ de Mars": {
            "character": (
                "Paris's most iconic skyline — the Iron Lady presiding over "
                "sweeping lawns and the winding Seine."
            ),
            "vibe_tags": ["iconic", "romance", "views", "photography"],
            "sights": [
                {
                    "name": "Eiffel Tower",
                    "type": "iconic landmark / observation deck",
                    "entry_fee_eur": 29,
                    "recommended_duration_hrs": 2.0,
                    "vibes": ["iconic", "romance", "views", "photography"],
                    "tip": "Pre-book top-floor tickets. Go at dusk for the golden hour + light show.",
                },
                {
                    "name": "Champ de Mars",
                    "type": "park / picnic lawn",
                    "entry_fee_eur": 0,
                    "recommended_duration_hrs": 1.5,
                    "vibes": ["relaxed", "romance", "picnic", "photography"],
                    "tip": "Buy a bottle of Bordeaux and a cheese board from the nearby market.",
                },
                {
                    "name": "Musée du Quai Branly",
                    "type": "arts of Africa, Asia, Americas museum",
                    "entry_fee_eur": 12,
                    "recommended_duration_hrs": 2.0,
                    "vibes": ["culture", "art", "history"],
                    "tip": "Underrated museum with a beautiful rooftop restaurant.",
                },
            ],
            "restaurants": [
                {
                    "name": "Le Marché du Champ de Mars",
                    "cuisine": "food market / picnic supplies",
                    "avg_cost_per_person_eur": 14,
                    "must_try": True,
                    "vibes": ["foodie", "local", "budget", "picnic"],
                    "tip": "Open Sat & Sun mornings. Best cheese, charcuterie and wine selection.",
                },
                {
                    "name": "Brasserie Thoumieux",
                    "cuisine": "French brasserie",
                    "avg_cost_per_person_eur": 45,
                    "must_try": False,
                    "vibes": ["foodie", "dinner", "romance"],
                    "tip": "Consistently ranked one of Paris's best brasseries.",
                },
            ],
        },
        "Saint-Germain-des-Prés": {
            "character": (
                "The Left Bank's intellectual heart — literary cafés, "
                "independent bookshops, and the Musée d'Orsay."
            ),
            "vibe_tags": ["culture", "foodie", "shopping", "intellectual", "romance"],
            "sights": [
                {
                    "name": "Musée d'Orsay",
                    "type": "Impressionist art museum",
                    "entry_fee_eur": 16,
                    "recommended_duration_hrs": 3.0,
                    "vibes": ["art", "culture", "history", "impressionism"],
                    "tip": "Monet, Renoir, Van Gogh. Book online. Thursday evenings are quieter.",
                },
                {
                    "name": "Café de Flore / Les Deux Magots",
                    "type": "historic literary cafés",
                    "entry_fee_eur": 0,
                    "recommended_duration_hrs": 1.0,
                    "vibes": ["culture", "history", "coffee", "romance"],
                    "tip": "Sartre and Beauvoir were regulars. Coffee is pricey but the experience is worth it.",
                },
                {
                    "name": "Luxembourg Gardens",
                    "type": "palace garden",
                    "entry_fee_eur": 0,
                    "recommended_duration_hrs": 1.5,
                    "vibes": ["relaxed", "photography", "romance", "picnic"],
                    "tip": "Play chess with the old men, or rent one of the green metal chairs.",
                },
                {
                    "name": "Shakespeare and Company",
                    "type": "iconic English bookshop",
                    "entry_fee_eur": 0,
                    "recommended_duration_hrs": 0.75,
                    "vibes": ["culture", "intellectual", "photography"],
                    "tip": "Get your book stamped — it's a free souvenir.",
                },
            ],
            "restaurants": [
                {
                    "name": "Brasserie Lipp",
                    "cuisine": "classic Alsatian brasserie",
                    "avg_cost_per_person_eur": 44,
                    "must_try": True,
                    "vibes": ["history", "foodie", "dinner", "local"],
                    "tip": "A Saint-Germain institution since 1880. Order the choucroute.",
                },
                {
                    "name": "Pierre Hermé",
                    "cuisine": "patisserie",
                    "avg_cost_per_person_eur": 12,
                    "must_try": True,
                    "vibes": ["foodie", "sweet", "luxury"],
                    "tip": "Best macarons in Paris. Ispahan (rose-lychee-raspberry) is unmissable.",
                },
                {
                    "name": "Polidor",
                    "cuisine": "old-style French canteen",
                    "avg_cost_per_person_eur": 28,
                    "must_try": True,
                    "vibes": ["history", "foodie", "budget", "local"],
                    "tip": "Opened 1845. Shared tables, hearty portions, great value. Cash only.",
                },
            ],
        },
    },
}

# ─────────────────────────────────────────────────────────────────────────────
# COST REFERENCE DATA
# ─────────────────────────────────────────────────────────────────────────────

LOCAL_COSTS: dict = {
    "paris": {
        "metro_single_eur": 2.15,
        "metro_day_pass_eur": 14.00,
        "cdg_airport_transfer_eur": 11.80,   # RER B train
        "taxi_short_ride_eur": 14,
        "taxi_long_ride_eur": 25,
        "coffee_eur": 3.5,
        "bottled_water_eur": 2.0,
        "museum_pass_2day_eur": 52,           # Paris Museum Pass (saves on individual entry)
        "museum_pass_4day_eur": 72,
        "typical_tip_pct": 5,
        "meal_estimates": {
            "budget": {
                "breakfast": 7,
                "lunch": 14,
                "dinner": 22,
                "note": "Bakeries, markets, budget bistros",
            },
            "mid_range": {
                "breakfast": 12,
                "lunch": 22,
                "dinner": 42,
                "note": "Typical brasseries and bistros",
            },
            "upscale": {
                "breakfast": 20,
                "lunch": 45,
                "dinner": 80,
                "note": "Gastronomic and listed restaurants",
            },
        },
    },
}


# ─────────────────────────────────────────────────────────────────────────────
# PUBLIC HELPER FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────────

def get_transport_options(destination: str, origin: str) -> list[dict]:
    dest = destination.lower().strip()
    orig = origin.lower().strip()
    return TRANSPORT_OPTIONS.get(dest, {}).get(orig, [])


def get_hotel_options(destination: str) -> list[dict]:
    return HOTELS.get(destination.lower().strip(), [])


def get_city_guide(destination: str) -> dict:
    return CITY_GUIDE.get(destination.lower().strip(), {})


def get_local_costs(destination: str) -> dict:
    return LOCAL_COSTS.get(destination.lower().strip(), {})
