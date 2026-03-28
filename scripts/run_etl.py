#!/usr/bin/env python3
"""CLI script to run ETL pipeline."""

import argparse
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.etl.pipeline import run_pipeline
from backend.data_collection.tripadvisor import DESTINATIONS


def main():
    parser = argparse.ArgumentParser(description="Run ETL pipeline")
    parser.add_argument("destinations", nargs="*", help="Destination keys to process")
    parser.add_argument("--all", action="store_true", help="Process all destinations")
    parser.add_argument("--seed", action="store_true", help="Create seed data without Apify")
    args = parser.parse_args()

    if args.seed:
        create_seed_data()
        return

    if args.all:
        keys = list(DESTINATIONS.keys())
    elif args.destinations:
        keys = args.destinations
    else:
        from backend.config import RAW_DATA_DIR
        keys = []
        for key in DESTINATIONS:
            if os.path.exists(os.path.join(RAW_DATA_DIR, f"{key}_hotels.json")):
                keys.append(key)
        if not keys:
            print("No raw data found. Run collect_data.py first or use --seed.")
            return

    results = run_pipeline(keys)
    print("\n=== ETL Summary ===")
    for key, result in results.items():
        print(f"  {key}: {result}")


def create_seed_data():
    """Create seed data for development without Apify."""
    from backend.database import SessionLocal, init_db
    from backend.models import Destination, Accommodation, Attraction, Restaurant, Flight
    from backend.etl.transformers import DESTINATION_META, FLIGHT_DATA
    from backend.etl.enrichment import enrich_destination
    import json

    init_db()
    db = SessionLocal()

    seed = ["japan", "thailand", "indonesia", "france", "vietnam"]

    for key in seed:
        dest_info = DESTINATIONS[key]
        meta = DESTINATION_META[key]

        destination = Destination(
            name=dest_info["query"],
            name_ko=dest_info["name_ko"],
            region=dest_info["region"],
            major_cities=json.dumps(dest_info.get("major_cities", []), ensure_ascii=False),
            latitude=meta["lat"], longitude=meta["lng"],
            climate_type=meta["climate_type"],
            best_months=json.dumps(meta["best_months"]),
            avg_daily_budget_usd=meta["avg_daily_budget_usd"],
            budget_tier=meta["budget_tier"],
            safety_score=meta["safety_score"],
            tags=json.dumps([]),
        )
        db.add(destination)
        db.flush()

        for h in _sample_hotels(key):
            db.add(Accommodation(destination_id=destination.id, **h))
        for a in _sample_attractions(key):
            db.add(Attraction(destination_id=destination.id, **a))
        for r in _sample_restaurants(key):
            db.add(Restaurant(destination_id=destination.id, **r))

        flight = FLIGHT_DATA.get(key)
        if flight:
            db.add(Flight(destination_id=destination.id, origin="ICN", **flight))

        db.commit()
        enrich_destination(db, destination)
        print(f"  Seeded: {key} ({dest_info['name_ko']})")

    db.close()
    print("\nSeed data created!")


def _sample_hotels(key):
    data = {
        "japan": [
            {"source": "seed", "name": "Park Hyatt Tokyo", "type": "hotel", "rating": 4.7, "review_count": 3200, "price_per_night_usd": 400, "price_tier": "luxury", "amenities": "[]", "url": ""},
            {"source": "seed", "name": "Shinjuku Granbell Hotel", "type": "hotel", "rating": 4.3, "review_count": 1800, "price_per_night_usd": 90, "price_tier": "moderate", "amenities": "[]", "url": ""},
            {"source": "seed", "name": "Khaosan Tokyo Kabuki", "type": "hostel", "rating": 4.0, "review_count": 900, "price_per_night_usd": 25, "price_tier": "budget", "amenities": "[]", "url": ""},
        ],
        "thailand": [
            {"source": "seed", "name": "Mandarin Oriental Bangkok", "type": "hotel", "rating": 4.8, "review_count": 4500, "price_per_night_usd": 350, "price_tier": "luxury", "amenities": "[]", "url": ""},
            {"source": "seed", "name": "Ibis Bangkok Riverside", "type": "hotel", "rating": 4.1, "review_count": 2100, "price_per_night_usd": 40, "price_tier": "budget", "amenities": "[]", "url": ""},
        ],
        "indonesia": [
            {"source": "seed", "name": "Four Seasons Bali at Sayan", "type": "resort", "rating": 4.9, "review_count": 2800, "price_per_night_usd": 500, "price_tier": "luxury", "amenities": "[]", "url": ""},
            {"source": "seed", "name": "Ubud Village Hotel", "type": "hotel", "rating": 4.4, "review_count": 1200, "price_per_night_usd": 55, "price_tier": "moderate", "amenities": "[]", "url": ""},
        ],
        "france": [
            {"source": "seed", "name": "Le Meurice", "type": "hotel", "rating": 4.8, "review_count": 3100, "price_per_night_usd": 600, "price_tier": "luxury", "amenities": "[]", "url": ""},
            {"source": "seed", "name": "Generator Paris", "type": "hostel", "rating": 4.0, "review_count": 2200, "price_per_night_usd": 35, "price_tier": "budget", "amenities": "[]", "url": ""},
        ],
        "vietnam": [
            {"source": "seed", "name": "InterContinental Danang", "type": "resort", "rating": 4.7, "review_count": 2600, "price_per_night_usd": 250, "price_tier": "luxury", "amenities": "[]", "url": ""},
            {"source": "seed", "name": "Memory Hostel", "type": "hostel", "rating": 4.1, "review_count": 400, "price_per_night_usd": 10, "price_tier": "budget", "amenities": "[]", "url": ""},
        ],
    }
    return data.get(key, [])


def _sample_attractions(key):
    data = {
        "japan": [
            {"source": "seed", "name": "Senso-ji Temple", "category": "culture", "rating": 4.6, "review_count": 15000, "price_usd": 0, "description": "Ancient Buddhist temple", "url": ""},
            {"source": "seed", "name": "Fushimi Inari Shrine", "category": "culture", "rating": 4.7, "review_count": 20000, "price_usd": 0, "description": "Thousands of torii gates", "url": ""},
            {"source": "seed", "name": "Shinjuku Gyoen", "category": "nature", "rating": 4.6, "review_count": 8000, "price_usd": 3, "description": "Beautiful garden", "url": ""},
            {"source": "seed", "name": "TeamLab Borderless", "category": "culture", "rating": 4.7, "review_count": 5000, "price_usd": 25, "description": "Digital art museum", "url": ""},
            {"source": "seed", "name": "Tsukiji Market", "category": "food", "rating": 4.4, "review_count": 7000, "price_usd": 0, "description": "Famous food market", "url": ""},
            {"source": "seed", "name": "Dotonbori", "category": "shopping", "rating": 4.3, "review_count": 10000, "price_usd": 0, "description": "Osaka neon district", "url": ""},
        ],
        "thailand": [
            {"source": "seed", "name": "Grand Palace", "category": "culture", "rating": 4.5, "review_count": 20000, "price_usd": 15, "description": "Royal palace complex", "url": ""},
            {"source": "seed", "name": "Chatuchak Market", "category": "shopping", "rating": 4.4, "review_count": 12000, "price_usd": 0, "description": "Huge weekend market", "url": ""},
            {"source": "seed", "name": "Phi Phi Islands", "category": "nature", "rating": 4.6, "review_count": 15000, "price_usd": 30, "description": "Stunning island tour", "url": ""},
            {"source": "seed", "name": "Erawan Spa", "category": "relaxation", "rating": 4.5, "review_count": 1500, "price_usd": 40, "description": "Thai massage", "url": ""},
            {"source": "seed", "name": "Khao San Road", "category": "nightlife", "rating": 4.0, "review_count": 8000, "price_usd": 0, "description": "Backpacker nightlife", "url": ""},
        ],
        "indonesia": [
            {"source": "seed", "name": "Tegallalang Rice Terraces", "category": "nature", "rating": 4.4, "review_count": 9000, "price_usd": 2, "description": "Iconic rice paddies", "url": ""},
            {"source": "seed", "name": "Uluwatu Temple", "category": "culture", "rating": 4.5, "review_count": 11000, "price_usd": 3, "description": "Cliff-top temple", "url": ""},
            {"source": "seed", "name": "Bali Surf Lessons", "category": "adventure", "rating": 4.6, "review_count": 2000, "price_usd": 30, "description": "Surfing lessons", "url": ""},
            {"source": "seed", "name": "Ubud Monkey Forest", "category": "nature", "rating": 4.3, "review_count": 8000, "price_usd": 5, "description": "Sacred monkey sanctuary", "url": ""},
            {"source": "seed", "name": "Bali Spa Retreat", "category": "relaxation", "rating": 4.7, "review_count": 1800, "price_usd": 25, "description": "Balinese spa", "url": ""},
        ],
        "france": [
            {"source": "seed", "name": "Eiffel Tower", "category": "culture", "rating": 4.6, "review_count": 80000, "price_usd": 25, "description": "Iconic landmark", "url": ""},
            {"source": "seed", "name": "Louvre Museum", "category": "culture", "rating": 4.7, "review_count": 70000, "price_usd": 17, "description": "World's largest museum", "url": ""},
            {"source": "seed", "name": "Luxembourg Gardens", "category": "nature", "rating": 4.6, "review_count": 15000, "price_usd": 0, "description": "Beautiful park", "url": ""},
            {"source": "seed", "name": "Champs-Elysees", "category": "shopping", "rating": 4.2, "review_count": 12000, "price_usd": 0, "description": "Luxury shopping", "url": ""},
        ],
        "vietnam": [
            {"source": "seed", "name": "Ha Long Bay", "category": "nature", "rating": 4.6, "review_count": 25000, "price_usd": 30, "description": "UNESCO limestone karsts", "url": ""},
            {"source": "seed", "name": "Hoi An Ancient Town", "category": "culture", "rating": 4.7, "review_count": 20000, "price_usd": 5, "description": "Historic trading port", "url": ""},
            {"source": "seed", "name": "My Khe Beach", "category": "nature", "rating": 4.5, "review_count": 5000, "price_usd": 0, "description": "Beautiful city beach", "url": ""},
            {"source": "seed", "name": "Ba Na Hills", "category": "adventure", "rating": 4.3, "review_count": 8000, "price_usd": 25, "description": "Golden Bridge", "url": ""},
            {"source": "seed", "name": "Cu Chi Tunnels", "category": "culture", "rating": 4.4, "review_count": 12000, "price_usd": 10, "description": "War-era tunnels", "url": ""},
        ],
    }
    return data.get(key, [])


def _sample_restaurants(key):
    data = {
        "japan": [
            {"source": "seed", "name": "Ichiran Ramen", "cuisine_type": "Japanese, Ramen", "rating": 4.5, "review_count": 8000, "price_level": "$", "url": ""},
            {"source": "seed", "name": "Sushi Dai", "cuisine_type": "Japanese, Sushi", "rating": 4.7, "review_count": 5000, "price_level": "$$", "url": ""},
            {"source": "seed", "name": "Narisawa", "cuisine_type": "Fine Dining", "rating": 4.8, "review_count": 1200, "price_level": "$$$$", "url": ""},
        ],
        "thailand": [
            {"source": "seed", "name": "Jay Fai", "cuisine_type": "Thai, Street Food", "rating": 4.6, "review_count": 4000, "price_level": "$$$", "url": ""},
            {"source": "seed", "name": "Pad Thai Thip Samai", "cuisine_type": "Thai", "rating": 4.4, "review_count": 6000, "price_level": "$", "url": ""},
            {"source": "seed", "name": "Gaggan Anand", "cuisine_type": "Indian, Thai", "rating": 4.8, "review_count": 2000, "price_level": "$$$$", "url": ""},
        ],
        "indonesia": [
            {"source": "seed", "name": "Locavore", "cuisine_type": "Indonesian, Modern", "rating": 4.7, "review_count": 1500, "price_level": "$$$$", "url": ""},
            {"source": "seed", "name": "Warung Babi Guling", "cuisine_type": "Indonesian", "rating": 4.5, "review_count": 3000, "price_level": "$", "url": ""},
        ],
        "france": [
            {"source": "seed", "name": "Le Jules Verne", "cuisine_type": "French", "rating": 4.5, "review_count": 3500, "price_level": "$$$$", "url": ""},
            {"source": "seed", "name": "L'As du Fallafel", "cuisine_type": "Middle Eastern", "rating": 4.6, "review_count": 8000, "price_level": "$", "url": ""},
        ],
        "vietnam": [
            {"source": "seed", "name": "Pho Thin", "cuisine_type": "Vietnamese", "rating": 4.5, "review_count": 5000, "price_level": "$", "url": ""},
            {"source": "seed", "name": "Banh Mi Phuong", "cuisine_type": "Vietnamese", "rating": 4.6, "review_count": 8000, "price_level": "$", "url": ""},
            {"source": "seed", "name": "Madame Lan", "cuisine_type": "Vietnamese", "rating": 4.2, "review_count": 3000, "price_level": "$$", "url": ""},
        ],
    }
    return data.get(key, [])


if __name__ == "__main__":
    main()
