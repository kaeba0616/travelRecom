"""Core recommendation engine: filter -> score -> rank -> diversify."""

import json

from sqlalchemy.orm import Session

from backend.models import Destination, Accommodation, Attraction, Flight
from backend.schemas import (
    SurveyResponse, RecommendationResponse, RecommendationItem,
    ScoreBreakdown, AccommodationOut, AttractionOut,
)
from backend.engine.filters import apply_hard_filters
from backend.engine.scorer import compute_total_score


def recommend(db: Session, survey: SurveyResponse,
              max_results: int = 10) -> RecommendationResponse:
    """Generate travel recommendations based on survey responses."""
    # 1. Load all destinations
    all_destinations = db.query(Destination).all()

    # 2. Apply hard filters
    candidates = apply_hard_filters(db, all_destinations, survey)
    total_candidates = len(candidates)

    # 3. Score each candidate
    scored = []
    for dest in candidates:
        score, breakdown = compute_total_score(db, dest, survey)
        scored.append((dest, score, breakdown))

    # 4. Sort by score descending
    scored.sort(key=lambda x: x[1], reverse=True)

    # 5. Diversify: max 2 per region
    diversified = _diversify(scored, max_per_region=2, total=max_results)

    # 6. Build response with enriched data
    recommendations = []
    for dest, score, breakdown in diversified:
        item = _build_recommendation_item(db, dest, score, breakdown, survey)
        recommendations.append(item)

    return RecommendationResponse(
        recommendations=recommendations,
        total_candidates=total_candidates,
    )


def _diversify(scored: list, max_per_region: int = 2,
               total: int = 10) -> list:
    """Ensure regional diversity in results."""
    region_counts = {}
    result = []

    for entry in scored:
        dest = entry[0]
        region = dest.region
        if region_counts.get(region, 0) < max_per_region:
            result.append(entry)
            region_counts[region] = region_counts.get(region, 0) + 1
        if len(result) >= total:
            break

    return result


def _build_recommendation_item(db: Session, dest: Destination,
                                score: float, breakdown: dict,
                                survey: SurveyResponse) -> RecommendationItem:
    """Build a rich recommendation item with accommodation/attraction highlights."""
    # Top accommodations (best rated, matching budget)
    accommodations = (
        db.query(Accommodation)
        .filter_by(destination_id=dest.id)
        .order_by(Accommodation.rating.desc())
        .limit(3)
        .all()
    )

    # Top attractions (best rated)
    attractions = (
        db.query(Attraction)
        .filter_by(destination_id=dest.id)
        .order_by(Attraction.rating.desc())
        .limit(3)
        .all()
    )

    # Flight info
    flight = db.query(Flight).filter_by(
        destination_id=dest.id, origin=survey.departure
    ).first()
    if not flight:
        flight = db.query(Flight).filter_by(
            destination_id=dest.id, origin="ICN"
        ).first()

    try:
        tags = json.loads(dest.tags or "[]")
    except (json.JSONDecodeError, TypeError):
        tags = []

    try:
        major_cities = json.loads(dest.major_cities or "[]")
    except (json.JSONDecodeError, TypeError):
        major_cities = []

    return RecommendationItem(
        destination_id=dest.id,
        name=dest.name,
        name_ko=dest.name_ko,
        region=dest.region,
        major_cities=major_cities,
        match_score=score,
        score_breakdown=ScoreBreakdown(**breakdown),
        budget_tier=dest.budget_tier,
        avg_daily_budget_usd=dest.avg_daily_budget_usd,
        climate_type=dest.climate_type,
        safety_score=dest.safety_score,
        image_url=dest.image_url,
        tags=tags,
        flight_hours=flight.flight_hours if flight else None,
        flight_price_usd=flight.avg_price_usd if flight else None,
        top_accommodations=[
            AccommodationOut(
                name=a.name,
                type=a.type,
                rating=a.rating,
                price_per_night_usd=a.price_per_night_usd,
                price_tier=a.price_tier,
            ) for a in accommodations
        ],
        top_attractions=[
            AttractionOut(
                name=a.name,
                category=a.category,
                rating=a.rating,
                description=a.description,
            ) for a in attractions
        ],
    )
