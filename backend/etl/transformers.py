"""Transform raw Apify JSON data into normalized DB records."""

import json
import re
from backend.data_collection.tripadvisor import DESTINATIONS


# Country-level metadata
DESTINATION_META = {
    "japan": {"climate_type": "temperate", "best_months": [3,4,5,10,11], "avg_daily_budget_usd": 110, "budget_tier": "moderate", "safety_score": 9.0, "lat": 35.6762, "lng": 139.6503},
    "taiwan": {"climate_type": "temperate", "best_months": [3,4,5,10,11], "avg_daily_budget_usd": 70, "budget_tier": "moderate", "safety_score": 9.0, "lat": 25.033, "lng": 121.5654},
    "hong_kong": {"climate_type": "temperate", "best_months": [10,11,12,3,4], "avg_daily_budget_usd": 120, "budget_tier": "moderate", "safety_score": 8.5, "lat": 22.3193, "lng": 114.1694},
    "thailand": {"climate_type": "tropical", "best_months": [11,12,1,2,3], "avg_daily_budget_usd": 45, "budget_tier": "budget", "safety_score": 7.5, "lat": 13.7563, "lng": 100.5018},
    "vietnam": {"climate_type": "tropical", "best_months": [2,3,4,5,10,11], "avg_daily_budget_usd": 38, "budget_tier": "budget", "safety_score": 8.0, "lat": 16.0544, "lng": 108.2022},
    "singapore": {"climate_type": "tropical", "best_months": [2,3,4,5,6,7,8,9,10], "avg_daily_budget_usd": 150, "budget_tier": "luxury", "safety_score": 9.5, "lat": 1.3521, "lng": 103.8198},
    "indonesia": {"climate_type": "tropical", "best_months": [4,5,6,7,8,9,10], "avg_daily_budget_usd": 50, "budget_tier": "budget", "safety_score": 7.5, "lat": -8.3405, "lng": 115.092},
    "philippines": {"climate_type": "tropical", "best_months": [1,2,3,4,5], "avg_daily_budget_usd": 45, "budget_tier": "budget", "safety_score": 7.0, "lat": 10.3157, "lng": 123.8854},
    "malaysia": {"climate_type": "tropical", "best_months": [5,6,7,8,9], "avg_daily_budget_usd": 55, "budget_tier": "budget", "safety_score": 7.5, "lat": 3.139, "lng": 101.6869},
    "france": {"climate_type": "temperate", "best_months": [4,5,6,9,10], "avg_daily_budget_usd": 180, "budget_tier": "luxury", "safety_score": 7.5, "lat": 48.8566, "lng": 2.3522},
    "uk": {"climate_type": "temperate", "best_months": [5,6,7,8,9], "avg_daily_budget_usd": 200, "budget_tier": "luxury", "safety_score": 8.0, "lat": 51.5074, "lng": -0.1278},
    "spain": {"climate_type": "temperate", "best_months": [4,5,6,9,10], "avg_daily_budget_usd": 130, "budget_tier": "moderate", "safety_score": 7.5, "lat": 41.3851, "lng": 2.1734},
    "italy": {"climate_type": "temperate", "best_months": [4,5,6,9,10], "avg_daily_budget_usd": 130, "budget_tier": "moderate", "safety_score": 7.0, "lat": 41.9028, "lng": 12.4964},
    "czech": {"climate_type": "cold", "best_months": [5,6,7,8,9], "avg_daily_budget_usd": 80, "budget_tier": "moderate", "safety_score": 8.5, "lat": 50.0755, "lng": 14.4378},
    "switzerland": {"climate_type": "cold", "best_months": [6,7,8,9,12,1,2], "avg_daily_budget_usd": 250, "budget_tier": "luxury", "safety_score": 9.5, "lat": 47.3769, "lng": 8.5417},
    "usa": {"climate_type": "temperate", "best_months": [4,5,6,9,10], "avg_daily_budget_usd": 200, "budget_tier": "luxury", "safety_score": 7.5, "lat": 40.7128, "lng": -74.006},
    "australia": {"climate_type": "temperate", "best_months": [9,10,11,12,1,2,3], "avg_daily_budget_usd": 180, "budget_tier": "luxury", "safety_score": 9.0, "lat": -33.8688, "lng": 151.2093},
    "guam": {"climate_type": "tropical", "best_months": [1,2,3,4,5], "avg_daily_budget_usd": 150, "budget_tier": "moderate", "safety_score": 8.5, "lat": 13.4443, "lng": 144.7937},
    "saipan": {"climate_type": "tropical", "best_months": [12,1,2,3,4,5], "avg_daily_budget_usd": 130, "budget_tier": "moderate", "safety_score": 8.5, "lat": 15.1773, "lng": 145.7493},
}

# Flight data from ICN (representative: cheapest major city in each country)
FLIGHT_DATA = {
    "japan": {"flight_hours": 2.5, "avg_price_usd": 220, "min_price_usd": 80},
    "taiwan": {"flight_hours": 2.5, "avg_price_usd": 230, "min_price_usd": 110},
    "hong_kong": {"flight_hours": 3.5, "avg_price_usd": 300, "min_price_usd": 150},
    "thailand": {"flight_hours": 5.5, "avg_price_usd": 350, "min_price_usd": 180},
    "vietnam": {"flight_hours": 4.5, "avg_price_usd": 280, "min_price_usd": 150},
    "singapore": {"flight_hours": 6.5, "avg_price_usd": 400, "min_price_usd": 220},
    "indonesia": {"flight_hours": 7.0, "avg_price_usd": 450, "min_price_usd": 250},
    "philippines": {"flight_hours": 4.5, "avg_price_usd": 320, "min_price_usd": 170},
    "malaysia": {"flight_hours": 6.5, "avg_price_usd": 380, "min_price_usd": 200},
    "france": {"flight_hours": 12.0, "avg_price_usd": 800, "min_price_usd": 500},
    "uk": {"flight_hours": 11.5, "avg_price_usd": 780, "min_price_usd": 480},
    "spain": {"flight_hours": 13.0, "avg_price_usd": 750, "min_price_usd": 470},
    "italy": {"flight_hours": 12.0, "avg_price_usd": 750, "min_price_usd": 460},
    "czech": {"flight_hours": 11.0, "avg_price_usd": 700, "min_price_usd": 440},
    "switzerland": {"flight_hours": 12.0, "avg_price_usd": 850, "min_price_usd": 530},
    "usa": {"flight_hours": 13.0, "avg_price_usd": 850, "min_price_usd": 500},
    "australia": {"flight_hours": 10.5, "avg_price_usd": 750, "min_price_usd": 450},
    "guam": {"flight_hours": 4.5, "avg_price_usd": 400, "min_price_usd": 250},
    "saipan": {"flight_hours": 4.5, "avg_price_usd": 420, "min_price_usd": 260},
}


CATEGORY_MAP = {
    "beach": "nature", "beaches": "nature", "park": "nature", "parks": "nature",
    "garden": "nature", "nature": "nature", "mountain": "nature", "lake": "nature",
    "hiking": "adventure", "outdoor": "adventure", "adventure": "adventure",
    "diving": "adventure", "water sports": "adventure", "surfing": "adventure",
    "museum": "culture", "temple": "culture", "shrine": "culture", "church": "culture",
    "historic": "culture", "history": "culture", "cultural": "culture",
    "monument": "culture", "palace": "culture", "castle": "culture",
    "market": "shopping", "shopping": "shopping", "mall": "shopping",
    "bar": "nightlife", "club": "nightlife", "nightlife": "nightlife",
    "spa": "relaxation", "massage": "relaxation", "resort": "relaxation", "wellness": "relaxation",
    "food": "food", "tour": "culture",
}


def categorize_attraction(name: str, subcategories: list[str] | None = None) -> str:
    """Map an attraction to our category system."""
    text = (name + " " + " ".join(subcategories or [])).lower()
    for keyword, category in CATEGORY_MAP.items():
        if keyword in text:
            return category
    return "culture"


def transform_hotel(raw: dict, destination_key: str) -> dict:
    """Transform a raw TripAdvisor hotel entry."""
    rating = raw.get("rating") or raw.get("averageRating")
    price = raw.get("priceRange") or raw.get("priceLevel") or raw.get("price")
    price_usd = _parse_price(price) if price else None
    subcat = raw.get("subcategories") or []
    hotel_type = subcat[0].lower() if subcat else "hotel"
    if "hostel" in hotel_type:
        hotel_type = "hostel"
    elif "resort" in hotel_type:
        hotel_type = "resort"
    else:
        hotel_type = "hotel"

    return {
        "source": "tripadvisor",
        "name": raw.get("name", ""),
        "type": hotel_type,
        "rating": float(rating) if rating else None,
        "review_count": raw.get("numberOfReviews") or raw.get("reviewCount") or 0,
        "price_per_night_usd": price_usd,
        "price_tier": _price_to_tier(price_usd),
        "amenities": json.dumps(raw.get("amenities", [])),
        "url": raw.get("webUrl") or raw.get("url", ""),
    }


def transform_restaurant(raw: dict) -> dict:
    """Transform a raw TripAdvisor restaurant entry."""
    rating = raw.get("rating") or raw.get("averageRating")

    cuisines_raw = raw.get("cuisine") or raw.get("cuisines") or []
    if cuisines_raw and isinstance(cuisines_raw[0], dict):
        cuisines = [c.get("name", "") for c in cuisines_raw[:3]]
    else:
        cuisines = cuisines_raw[:3] if isinstance(cuisines_raw, list) else []

    return {
        "source": "tripadvisor",
        "name": raw.get("name", ""),
        "cuisine_type": ", ".join(cuisines),
        "rating": float(rating) if rating else None,
        "review_count": raw.get("numberOfReviews") or raw.get("reviewCount") or 0,
        "price_level": raw.get("priceLevel") or raw.get("priceRange") or "",
        "url": raw.get("webUrl") or raw.get("url", ""),
    }


def transform_attraction(raw: dict) -> dict:
    """Transform a Google Places attraction entry."""
    name = raw.get("title") or raw.get("name", "")
    rating = raw.get("totalScore") or raw.get("rating")
    review_count = raw.get("reviewsCount") or raw.get("numberOfReviews") or 0

    category_name = raw.get("categoryName") or ""
    categories = raw.get("categories") or raw.get("subcategories") or []
    if isinstance(categories, str):
        categories = [categories]

    return {
        "source": "google_places",
        "name": name,
        "category": categorize_attraction(name, [category_name] + categories),
        "rating": float(rating) if rating else None,
        "review_count": review_count,
        "price_usd": 0,
        "description": raw.get("description") or "",
        "url": raw.get("url") or raw.get("webUrl", ""),
    }


def _parse_price(price) -> float | None:
    if isinstance(price, (int, float)):
        return float(price)
    if isinstance(price, str):
        nums = re.findall(r"[\d,.]+", price.replace(",", ""))
        if nums:
            return float(nums[0])
    return None


def _price_to_tier(price: float | None) -> str:
    if price is None:
        return "moderate"
    if price < 50:
        return "budget"
    if price < 150:
        return "moderate"
    return "luxury"
