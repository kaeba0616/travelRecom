"""Hard filters that eliminate destinations before scoring."""

from backend.models import Destination, Flight
from backend.schemas import SurveyResponse
from sqlalchemy.orm import Session


# Budget compatibility: allow one tier of flexibility
BUDGET_COMPAT = {
    "budget": {"budget", "moderate"},
    "moderate": {"budget", "moderate", "luxury"},
    "comfortable": {"moderate", "luxury"},
    "luxury": {"moderate", "luxury"},
}

# Max flight hours for short trips
DURATION_MAX_FLIGHT = {
    "weekend": 4.0,
    "short": 6.0,
    "week": 15.0,
    "long": 999.0,
}


def apply_hard_filters(db: Session, destinations: list[Destination],
                        survey: SurveyResponse) -> list[Destination]:
    """Remove destinations that clearly don't match."""
    filtered = []

    allowed_tiers = BUDGET_COMPAT.get(survey.budget, {"budget", "moderate", "luxury"})
    max_hours = DURATION_MAX_FLIGHT.get(survey.duration, 999.0)

    for dest in destinations:
        # Budget filter
        if dest.budget_tier and dest.budget_tier not in allowed_tiers:
            continue

        # Duration / flight time filter
        flight = db.query(Flight).filter_by(
            destination_id=dest.id, origin=survey.departure
        ).first()
        if flight and flight.flight_hours > max_hours:
            continue

        filtered.append(dest)

    return filtered
