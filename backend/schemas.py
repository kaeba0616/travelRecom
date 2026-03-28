"""Pydantic schemas for request/response models."""

from pydantic import BaseModel


class SurveyResponse(BaseModel):
    travel_styles: list[str]  # ["relaxation", "culture", ...]
    budget: str  # "budget" | "moderate" | "comfortable" | "luxury"
    climate: str  # "warm_dry" | "tropical" | "temperate" | "cold" | "any"
    duration: str  # "weekend" | "short" | "week" | "long"
    companions: str  # "solo" | "couple" | "family" | "friends"
    travel_month: str  # "spring" | "summer" | "fall" | "winter" | "undecided"
    departure: str  # "ICN" | "PUS" | "CJU" | "other"
    priorities: dict[str, int]  # {"value": 3, "safety": 4, ...}


class AccommodationOut(BaseModel):
    name: str
    type: str | None
    rating: float | None
    price_per_night_usd: float | None
    price_tier: str | None

    class Config:
        from_attributes = True


class AttractionOut(BaseModel):
    name: str
    category: str | None
    rating: float | None
    description: str | None

    class Config:
        from_attributes = True


class ScoreBreakdown(BaseModel):
    style: float
    budget: float
    climate: float
    season: float
    companion: float
    accessibility: float
    quality: float


class RecommendationItem(BaseModel):
    destination_id: int
    name: str
    name_ko: str
    region: str
    major_cities: list[str]
    match_score: float  # 0-100
    score_breakdown: ScoreBreakdown
    budget_tier: str | None
    avg_daily_budget_usd: float | None
    climate_type: str | None
    safety_score: float | None
    image_url: str | None
    tags: list[str]
    flight_hours: float | None
    flight_price_usd: float | None
    top_accommodations: list[AccommodationOut]
    top_attractions: list[AttractionOut]


class RecommendationResponse(BaseModel):
    recommendations: list[RecommendationItem]
    total_candidates: int
