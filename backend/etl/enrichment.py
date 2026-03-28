"""Compute dimension scores for each destination based on its data."""

from sqlalchemy.orm import Session
from backend.models import Destination, Attraction, Restaurant, Accommodation, DestinationScore


DIMENSIONS = ["adventure", "relaxation", "culture", "food", "nightlife", "nature", "budget", "luxury", "shopping"]


def compute_dimension_scores(db: Session, destination: Destination) -> list[dict]:
    """Compute normalized 0-1 scores for each dimension."""
    attractions = db.query(Attraction).filter_by(destination_id=destination.id).all()
    restaurants = db.query(Restaurant).filter_by(destination_id=destination.id).all()
    accommodations = db.query(Accommodation).filter_by(destination_id=destination.id).all()

    scores = {}

    # Category-based scores from attractions
    cat_counts = {}
    cat_ratings = {}
    for a in attractions:
        cat = a.category or "culture"
        cat_counts[cat] = cat_counts.get(cat, 0) + 1
        if a.rating:
            cat_ratings.setdefault(cat, []).append(a.rating)

    total_attractions = max(len(attractions), 1)

    # Nature, culture, adventure, nightlife, shopping, relaxation scores
    for dim in ["nature", "culture", "adventure", "nightlife", "shopping", "relaxation"]:
        count = cat_counts.get(dim, 0)
        avg_rating = (sum(cat_ratings.get(dim, [0])) / max(len(cat_ratings.get(dim, [1])), 1)) / 5.0
        proportion = min(count / total_attractions, 1.0)
        scores[dim] = round(proportion * 0.6 + avg_rating * 0.4, 3)

    # Food score: restaurant count and quality
    if restaurants:
        avg_food_rating = sum(r.rating for r in restaurants if r.rating) / max(
            sum(1 for r in restaurants if r.rating), 1)
        food_density = min(len(restaurants) / 20, 1.0)
        scores["food"] = round(food_density * 0.5 + (avg_food_rating / 5.0) * 0.5, 3)
    else:
        scores["food"] = 0.3  # default

    # Budget score: inverse of daily cost
    if destination.avg_daily_budget_usd:
        # $30/day = 1.0, $300/day = 0.0
        scores["budget"] = round(max(0, min(1, 1 - (destination.avg_daily_budget_usd - 30) / 270)), 3)
    else:
        scores["budget"] = 0.5

    # Luxury score: high-end accommodations
    luxury_count = sum(1 for a in accommodations if a.price_tier == "luxury")
    if accommodations:
        scores["luxury"] = round(min(luxury_count / max(len(accommodations), 1), 1.0), 3)
    else:
        scores["luxury"] = 0.3

    return [{"dimension": dim, "score": scores.get(dim, 0.3)} for dim in DIMENSIONS]


def enrich_destination(db: Session, destination: Destination):
    """Compute and store dimension scores for a destination."""
    # Remove old scores
    db.query(DestinationScore).filter_by(destination_id=destination.id).delete()

    scores = compute_dimension_scores(db, destination)
    for s in scores:
        db.add(DestinationScore(
            destination_id=destination.id,
            dimension=s["dimension"],
            score=s["score"],
        ))
    db.commit()
