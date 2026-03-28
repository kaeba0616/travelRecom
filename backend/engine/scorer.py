"""Scoring functions for each recommendation dimension."""

import json

from sqlalchemy.orm import Session

from backend.models import Destination, DestinationScore, Flight, Restaurant
from backend.schemas import SurveyResponse
from backend.survey.questions import SEASON_MONTHS, CLIMATE_COMPAT


def compute_style_match(db: Session, destination: Destination,
                        travel_styles: list[str]) -> float:
    """How well the destination's dimension scores align with user preferences."""
    if not travel_styles:
        return 0.5

    scores = db.query(DestinationScore).filter_by(destination_id=destination.id).all()
    score_map = {s.dimension: s.score for s in scores}

    total = 0.0
    for style in travel_styles:
        total += score_map.get(style, 0.3)

    return total / len(travel_styles)


def compute_budget_score(destination: Destination, budget: str) -> float:
    """How well the destination's cost aligns with user budget."""
    budget_ranges = {
        "budget": (0, 60),
        "moderate": (40, 150),
        "comfortable": (100, 300),
        "luxury": (150, 9999),
    }

    low, high = budget_ranges.get(budget, (0, 9999))
    cost = destination.avg_daily_budget_usd or 100

    if low <= cost <= high:
        return 1.0

    # How far outside the range
    if cost < low:
        diff = low - cost
    else:
        diff = cost - high

    return max(0, 1 - diff / 100)


def compute_climate_score(destination: Destination, climate_pref: str) -> float:
    """How well the climate matches user preference."""
    compat = CLIMATE_COMPAT.get(climate_pref, {})
    return compat.get(destination.climate_type, 0.5)


def compute_season_score(destination: Destination, travel_month: str) -> float:
    """How appropriate is this destination for the planned travel season."""
    months = SEASON_MONTHS.get(travel_month, list(range(1, 13)))

    try:
        best_months = json.loads(destination.best_months or "[]")
    except (json.JSONDecodeError, TypeError):
        return 0.5

    if not best_months:
        return 0.5

    overlap = len(set(months) & set(best_months))
    return min(overlap / len(months), 1.0)


def compute_companion_score(db: Session, destination: Destination,
                            companions: str) -> float:
    """Suitability for the travel companion type."""
    scores = db.query(DestinationScore).filter_by(destination_id=destination.id).all()
    score_map = {s.dimension: s.score for s in scores}
    safety = destination.safety_score or 7.0

    if companions == "solo":
        # Favor safe, social destinations
        return (safety / 10) * 0.6 + score_map.get("culture", 0.3) * 0.4

    if companions == "couple":
        # Favor romantic, relaxation, food destinations
        return (score_map.get("relaxation", 0.3) * 0.4 +
                score_map.get("food", 0.3) * 0.3 +
                score_map.get("nature", 0.3) * 0.3)

    if companions == "family":
        # Favor safe, nature, culture
        return ((safety / 10) * 0.4 +
                score_map.get("nature", 0.3) * 0.3 +
                score_map.get("culture", 0.3) * 0.3)

    if companions == "friends":
        # Favor nightlife, adventure, food
        return (score_map.get("nightlife", 0.3) * 0.3 +
                score_map.get("adventure", 0.3) * 0.4 +
                score_map.get("food", 0.3) * 0.3)

    return 0.5


def compute_flight_score(db: Session, destination: Destination,
                         departure: str, duration: str) -> float:
    """Accessibility based on flight time and price."""
    flight = db.query(Flight).filter_by(
        destination_id=destination.id, origin=departure
    ).first()

    # Fallback to ICN if no direct data
    if not flight:
        flight = db.query(Flight).filter_by(
            destination_id=destination.id, origin="ICN"
        ).first()

    if not flight:
        return 0.5

    # Flight time score: shorter = better, scaled by trip duration
    max_hours = {"weekend": 4, "short": 6, "week": 12, "long": 20}
    mh = max_hours.get(duration, 12)
    time_score = max(0, 1 - flight.flight_hours / mh)

    # Price score: cheaper = better
    price = flight.avg_price_usd or 500
    price_score = max(0, 1 - price / 1000)

    return time_score * 0.6 + price_score * 0.4


def compute_quality_score(db: Session, destination: Destination) -> float:
    """Overall destination quality from aggregated ratings."""
    scores = db.query(DestinationScore).filter_by(destination_id=destination.id).all()
    if not scores:
        return 0.5

    avg = sum(s.score for s in scores) / len(scores)
    safety_bonus = ((destination.safety_score or 7) / 10) * 0.3
    return avg * 0.7 + safety_bonus


def compute_total_score(db: Session, destination: Destination,
                        survey: SurveyResponse) -> tuple[float, dict]:
    """Compute weighted total score for a destination. Returns (score, breakdown)."""
    priorities = survey.priorities or {}

    breakdown = {
        "style": compute_style_match(db, destination, survey.travel_styles),
        "budget": compute_budget_score(destination, survey.budget),
        "climate": compute_climate_score(destination, survey.climate),
        "season": compute_season_score(destination, survey.travel_month),
        "companion": compute_companion_score(db, destination, survey.companions),
        "accessibility": compute_flight_score(db, destination, survey.departure, survey.duration),
        "quality": compute_quality_score(db, destination),
    }

    # Weights: base + user priority adjustments
    weights = {
        "style": 3.0,
        "budget": 1.0 + (priorities.get("value", 3) / 5) * 1.5,
        "climate": 1.5,
        "season": 1.0,
        "companion": 1.0,
        "accessibility": 0.5 + (priorities.get("accessibility", 3) / 5) * 1.5,
        "quality": 0.5 + (priorities.get("sightseeing", 3) / 5) * 1.5,
    }

    total = sum(breakdown[k] * weights[k] for k in breakdown)
    max_possible = sum(weights.values())
    final_score = round((total / max_possible) * 100, 1)

    # Round breakdown values
    breakdown = {k: round(v, 3) for k, v in breakdown.items()}

    return final_score, breakdown
