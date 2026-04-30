"""
City registry — add a new city here and it appears everywhere in the app automatically.
To add a city: create data/cities/yourcity.py with a YOUR_CITY_LOCATIONS list, then add one line below.
"""

from data.cities.paris import PARIS_LOCATIONS
from data.cities.bangkok import BANGKOK_LOCATIONS
from data.cities.karachi import KARACHI_LOCATIONS

CITY_REGISTRY = {
    "Paris": {
        "locations": PARIS_LOCATIONS,
        "center": (48.8566, 2.3522),
        "zoom": 13,
        "currency": "EUR",
        "flag": "🇫🇷",
    },
    "Bangkok": {
        "locations": BANGKOK_LOCATIONS,
        "center": (13.7563, 100.5018),
        "zoom": 13,
        "currency": "THB",
        "flag": "🇹🇭",
    },
    "Karachi": {
        "locations": KARACHI_LOCATIONS,
        "center": (24.8607, 67.0104),
        "zoom": 12,
        "currency": "PKR",
        "flag": "🇵🇰",
    },
}

CITY_TIERS = {
    "Paris": {
        1: {
            "label": "Budget",
            "transport_label": "Metro / Bus",
            "transport_cost_per_leg": 2.20,
            "meal_label": "Bakeries & Kebab shops",
            "meal_cost_per_day": 28.0,
            "hotel_label": "Hostel / Budget B&B",
            "hotel_cost_per_night": 35.0,
            "meals_per_day": 3,
        },
        2: {
            "label": "Mid-range",
            "transport_label": "Uber / Metro mix",
            "transport_cost_per_leg": 12.0,
            "meal_label": "Brasseries & Cafés",
            "meal_cost_per_day": 85.0,
            "hotel_label": "3-star Hotel",
            "hotel_cost_per_night": 150.0,
            "meals_per_day": 3,
        },
        3: {
            "label": "Luxury",
            "transport_label": "Private Chauffeur",
            "transport_cost_per_leg": 65.0,
            "meal_label": "Michelin-star Dining",
            "meal_cost_per_day": 380.0,
            "hotel_label": "5-star Palace Hotel",
            "hotel_cost_per_night": 650.0,
            "meals_per_day": 3,
        },
    },
    "Bangkok": {
        1: {
            "label": "Budget",
            "transport_label": "BTS / Bus / Tuk-tuk",
            "transport_cost_per_leg": 1.20,
            "meal_label": "Street food & Markets",
            "meal_cost_per_day": 8.0,
            "hotel_label": "Guesthouse / Hostel",
            "hotel_cost_per_night": 10.0,
            "meals_per_day": 3,
        },
        2: {
            "label": "Mid-range",
            "transport_label": "Grab / Taxi",
            "transport_cost_per_leg": 5.0,
            "meal_label": "Restaurants & Food courts",
            "meal_cost_per_day": 30.0,
            "hotel_label": "3-star Hotel",
            "hotel_cost_per_night": 45.0,
            "meals_per_day": 3,
        },
        3: {
            "label": "Luxury",
            "transport_label": "Private Car & Boat",
            "transport_cost_per_leg": 40.0,
            "meal_label": "Rooftop & Fine Dining",
            "meal_cost_per_day": 180.0,
            "hotel_label": "5-star Riverside Resort",
            "hotel_cost_per_night": 280.0,
            "meals_per_day": 3,
        },
    },
    "Karachi": {
        1: {
            "label": "Budget",
            "transport_label": "Rickshaw / Bus",
            "transport_cost_per_leg": 0.30,
            "meal_label": "Dhabas & Street food",
            "meal_cost_per_day": 3.5,
            "hotel_label": "Budget Guesthouse",
            "hotel_cost_per_night": 8.0,
            "meals_per_day": 3,
        },
        2: {
            "label": "Mid-range",
            "transport_label": "Careem / Indriver",
            "transport_cost_per_leg": 2.50,
            "meal_label": "Burns Road & Restaurants",
            "meal_cost_per_day": 18.0,
            "hotel_label": "3-star Hotel",
            "hotel_cost_per_night": 40.0,
            "meals_per_day": 3,
        },
        3: {
            "label": "Luxury",
            "transport_label": "Private Car / Luxury SUV",
            "transport_cost_per_leg": 18.0,
            "meal_label": "Kolachi & Fine Dining",
            "meal_cost_per_day": 80.0,
            "hotel_label": "5-star Hotel (PC / Movenpick)",
            "hotel_cost_per_night": 150.0,
            "meals_per_day": 3,
        },
    },
}

CATEGORY_COLORS = {
    "attraction": "#E74C3C",
    "museum":     "#9B59B6",
    "religious":  "#F39C12",
    "park":       "#27AE60",
    "market":     "#E67E22",
    "shopping":   "#3498DB",
    "restaurant": "#E91E8C",
    "beach":      "#1ABC9C",
    "hotel":      "#95A5A6",
}
