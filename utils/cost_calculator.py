"""
Trip cost calculator — combines admission fees, transport, meals, and hotel
across the 3-tier system per city.
"""

from typing import List, Dict
from data.models import Route


def calculate_trip_cost(
    routes: List[Route],
    tier: dict,
    num_days: int,
) -> Dict:
    """
    Returns a full cost breakdown dict.

    num_legs  = total location-to-location transitions across all days
    num_nights = num_days - 1  (arrive day 1, leave last day — no hotel last night)
                  but we always charge at least 1 night if num_days >= 1
    """
    num_nights = max(num_days - 1, 1)

    admission = sum(
        loc.cost_usd
        for route in routes
        for loc in route.sequence
    )

    num_legs = sum(
        max(route.num_locations - 1, 0)
        for route in routes
    )
    transport = num_legs * tier["transport_cost_per_leg"]

    meals = num_days * tier["meals_per_day"] * tier["meal_cost_per_day"]

    hotel = num_nights * tier["hotel_cost_per_night"]

    total = admission + transport + meals + hotel

    return {
        "admission":  round(admission, 2),
        "transport":  round(transport, 2),
        "meals":      round(meals, 2),
        "hotel":      round(hotel, 2),
        "total":      round(total, 2),
        "num_legs":   num_legs,
        "num_nights": num_nights,
        "per_day_avg": round(total / num_days, 2),
    }
