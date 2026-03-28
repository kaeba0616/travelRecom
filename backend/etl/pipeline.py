"""ETL pipeline: load raw JSON -> transform -> insert into SQLite."""

import json
import os

from sqlalchemy.orm import Session

from backend.config import RAW_DATA_DIR
from backend.database import SessionLocal, init_db
from backend.models import Destination, Accommodation, Attraction, Restaurant, Flight
from backend.data_collection.tripadvisor import DESTINATIONS
from backend.etl.transformers import (
    DESTINATION_META, FLIGHT_DATA,
    transform_hotel, transform_restaurant, transform_attraction,
)
from backend.etl.enrichment import enrich_destination


def load_raw_json(filename: str) -> list:
    filepath = os.path.join(RAW_DATA_DIR, filename)
    if not os.path.exists(filepath):
        return []
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def process_destination(db: Session, key: str):
    """Process all raw data for a single country and insert into DB."""
    dest_info = DESTINATIONS[key]
    meta = DESTINATION_META.get(key, {})

    # Upsert destination
    destination = db.query(Destination).filter_by(name=dest_info["query"]).first()
    if not destination:
        destination = Destination(
            name=dest_info["query"],
            name_ko=dest_info["name_ko"],
            region=dest_info["region"],
            major_cities=json.dumps(dest_info.get("major_cities", []), ensure_ascii=False),
            latitude=meta.get("lat"),
            longitude=meta.get("lng"),
            climate_type=meta.get("climate_type"),
            best_months=json.dumps(meta.get("best_months", [])),
            avg_daily_budget_usd=meta.get("avg_daily_budget_usd"),
            budget_tier=meta.get("budget_tier"),
            safety_score=meta.get("safety_score"),
            tags=json.dumps([]),
        )
        db.add(destination)
        db.flush()
    else:
        destination.climate_type = meta.get("climate_type", destination.climate_type)
        destination.best_months = json.dumps(meta.get("best_months", []))
        destination.avg_daily_budget_usd = meta.get("avg_daily_budget_usd", destination.avg_daily_budget_usd)
        destination.budget_tier = meta.get("budget_tier", destination.budget_tier)
        destination.safety_score = meta.get("safety_score", destination.safety_score)
        destination.major_cities = json.dumps(dest_info.get("major_cities", []), ensure_ascii=False)

    # Hotels
    raw_hotels = load_raw_json(f"{key}_hotels.json")
    for raw in raw_hotels:
        data = transform_hotel(raw, key)
        if data["name"]:
            db.add(Accommodation(destination_id=destination.id, **data))

    # Restaurants
    raw_restaurants = load_raw_json(f"{key}_restaurants.json")
    for raw in raw_restaurants:
        data = transform_restaurant(raw)
        if data["name"]:
            db.add(Restaurant(destination_id=destination.id, **data))

    # Attractions (from Google Places)
    raw_attractions = load_raw_json(f"{key}_google_places.json")
    for raw in raw_attractions:
        data = transform_attraction(raw)
        if data["name"]:
            db.add(Attraction(destination_id=destination.id, **data))

    # Flight data
    flight = FLIGHT_DATA.get(key)
    if flight:
        db.add(Flight(
            destination_id=destination.id,
            origin="ICN",
            avg_price_usd=flight["avg_price_usd"],
            min_price_usd=flight["min_price_usd"],
            flight_hours=flight["flight_hours"],
        ))

    # Compute tags from attractions
    categories = [a.category for a in db.query(Attraction).filter_by(destination_id=destination.id).all() if a.category]
    unique_tags = list(set(categories))
    destination.tags = json.dumps(unique_tags)

    db.commit()
    enrich_destination(db, destination)
    return destination


def run_pipeline(keys: list[str] | None = None):
    init_db()
    db = SessionLocal()
    keys = keys or list(DESTINATIONS.keys())
    results = {}
    try:
        for key in keys:
            print(f"Processing: {key}...")
            try:
                dest = process_destination(db, key)
                results[key] = f"OK (id={dest.id})"
            except Exception as e:
                db.rollback()
                results[key] = f"Error: {e}"
                print(f"  Error: {e}")
        return results
    finally:
        db.close()
