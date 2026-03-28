"""Tests for the recommendation engine (country-based)."""

import json
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.database import Base
from backend.models import Destination, Accommodation, Attraction, Restaurant, Flight, DestinationScore
from backend.schemas import SurveyResponse
from backend.engine.recommender import recommend


@pytest.fixture
def db():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    _seed_test_data(session)
    yield session
    session.close()


def _seed_test_data(db):
    indonesia = Destination(
        name="Indonesia", name_ko="인도네시아", region="Southeast Asia",
        major_cities=json.dumps(["발리", "자카르타"]),
        climate_type="tropical", best_months=json.dumps([4, 5, 6, 7, 8, 9, 10]),
        avg_daily_budget_usd=50, budget_tier="budget", safety_score=7.5,
        tags=json.dumps(["nature", "relaxation", "adventure"]),
    )
    japan = Destination(
        name="Japan", name_ko="일본", region="East Asia",
        major_cities=json.dumps(["도쿄", "오사카", "교토"]),
        climate_type="temperate", best_months=json.dumps([3, 4, 5, 10, 11]),
        avg_daily_budget_usd=110, budget_tier="moderate", safety_score=9.0,
        tags=json.dumps(["culture", "food", "shopping"]),
    )
    france = Destination(
        name="France", name_ko="프랑스", region="Europe",
        major_cities=json.dumps(["파리", "니스"]),
        climate_type="temperate", best_months=json.dumps([4, 5, 6, 9, 10]),
        avg_daily_budget_usd=180, budget_tier="luxury", safety_score=7.5,
        tags=json.dumps(["culture", "food", "shopping"]),
    )
    db.add_all([indonesia, japan, france])
    db.flush()

    for dest, scores in [
        (indonesia, {"nature": 0.8, "relaxation": 0.9, "adventure": 0.7, "culture": 0.4,
                     "food": 0.5, "nightlife": 0.5, "shopping": 0.3, "budget": 0.9, "luxury": 0.3}),
        (japan, {"nature": 0.3, "relaxation": 0.3, "adventure": 0.3, "culture": 0.8,
                 "food": 0.9, "nightlife": 0.5, "shopping": 0.8, "budget": 0.3, "luxury": 0.6}),
        (france, {"nature": 0.3, "relaxation": 0.4, "adventure": 0.2, "culture": 0.9,
                  "food": 0.8, "nightlife": 0.6, "shopping": 0.8, "budget": 0.1, "luxury": 0.9}),
    ]:
        for dim, score in scores.items():
            db.add(DestinationScore(destination_id=dest.id, dimension=dim, score=score))

    db.add(Flight(destination_id=indonesia.id, origin="ICN", avg_price_usd=450, min_price_usd=250, flight_hours=7.0))
    db.add(Flight(destination_id=japan.id, origin="ICN", avg_price_usd=220, min_price_usd=80, flight_hours=2.5))
    db.add(Flight(destination_id=france.id, origin="ICN", avg_price_usd=800, min_price_usd=500, flight_hours=12.0))

    db.add(Accommodation(destination_id=indonesia.id, source="seed", name="Bali Resort",
                         type="resort", rating=4.5, price_per_night_usd=60, price_tier="moderate", amenities="[]", url=""))
    db.add(Attraction(destination_id=indonesia.id, source="seed", name="Rice Terraces",
                      category="nature", rating=4.5, review_count=9000, price_usd=2, url=""))
    db.add(Attraction(destination_id=japan.id, source="seed", name="Senso-ji",
                      category="culture", rating=4.6, review_count=15000, price_usd=0, url=""))
    db.commit()


def test_beach_lover_gets_indonesia(db):
    survey = SurveyResponse(
        travel_styles=["relaxation", "nature"],
        budget="budget", climate="tropical", duration="week",
        companions="couple", travel_month="summer", departure="ICN",
        priorities={"value": 5, "safety": 3, "food_quality": 3, "sightseeing": 3, "accessibility": 2},
    )
    result = recommend(db, survey)
    names = [r.name for r in result.recommendations]
    assert "Indonesia" in names
    assert names.index("Indonesia") <= 1


def test_culture_lover_gets_japan(db):
    survey = SurveyResponse(
        travel_styles=["culture", "food"],
        budget="moderate", climate="temperate", duration="short",
        companions="friends", travel_month="spring", departure="ICN",
        priorities={"value": 3, "safety": 4, "food_quality": 5, "sightseeing": 5, "accessibility": 4},
    )
    result = recommend(db, survey)
    names = [r.name for r in result.recommendations]
    assert "Japan" in names
    assert names.index("Japan") <= 1


def test_budget_filter_excludes_luxury(db):
    survey = SurveyResponse(
        travel_styles=["culture"],
        budget="budget", climate="any", duration="week",
        companions="solo", travel_month="undecided", departure="ICN",
        priorities={"value": 5, "safety": 3, "food_quality": 3, "sightseeing": 3, "accessibility": 3},
    )
    result = recommend(db, survey)
    names = [r.name for r in result.recommendations]
    assert "France" not in names


def test_weekend_trip_filters_far_destinations(db):
    survey = SurveyResponse(
        travel_styles=["culture"],
        budget="moderate", climate="any", duration="weekend",
        companions="couple", travel_month="spring", departure="ICN",
        priorities={"value": 3, "safety": 3, "food_quality": 3, "sightseeing": 3, "accessibility": 5},
    )
    result = recommend(db, survey)
    names = [r.name for r in result.recommendations]
    assert "Japan" in names      # 2.5h
    assert "France" not in names  # 12h


def test_response_has_major_cities(db):
    survey = SurveyResponse(
        travel_styles=["culture"],
        budget="moderate", climate="any", duration="week",
        companions="solo", travel_month="undecided", departure="ICN",
        priorities={"value": 3, "safety": 3, "food_quality": 3, "sightseeing": 3, "accessibility": 3},
    )
    result = recommend(db, survey)
    for rec in result.recommendations:
        assert isinstance(rec.major_cities, list)
        assert 0 <= rec.match_score <= 100
