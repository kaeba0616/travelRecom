from datetime import datetime, timezone

from sqlalchemy import Column, Integer, Text, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from backend.database import Base


class Destination(Base):
    """A destination is a country (or territory)."""
    __tablename__ = "destinations"

    id = Column(Integer, primary_key=True)
    name = Column(Text, nullable=False)          # "Japan"
    name_ko = Column(Text, nullable=False)        # "일본"
    region = Column(Text, nullable=False)          # "East Asia"
    major_cities = Column(Text)                    # JSON: ["도쿄", "오사카", "교토"]
    latitude = Column(Float)
    longitude = Column(Float)
    climate_type = Column(Text)  # tropical, temperate, arid, cold
    best_months = Column(Text)   # JSON array e.g. "[3,4,5,10,11]"
    avg_daily_budget_usd = Column(Float)
    budget_tier = Column(Text)   # budget, moderate, luxury
    safety_score = Column(Float)
    description_ko = Column(Text)
    image_url = Column(Text)
    tags = Column(Text)          # JSON array e.g. '["culture","food","shopping"]'
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc),
                        onupdate=lambda: datetime.now(timezone.utc))

    accommodations = relationship("Accommodation", back_populates="destination")
    attractions = relationship("Attraction", back_populates="destination")
    restaurants = relationship("Restaurant", back_populates="destination")
    flights = relationship("Flight", back_populates="destination")
    scores = relationship("DestinationScore", back_populates="destination")


class Accommodation(Base):
    __tablename__ = "accommodations"

    id = Column(Integer, primary_key=True)
    destination_id = Column(Integer, ForeignKey("destinations.id"), nullable=False)
    source = Column(Text)  # tripadvisor, booking, airbnb
    name = Column(Text, nullable=False)
    type = Column(Text)  # hotel, hostel, airbnb, resort
    rating = Column(Float)
    review_count = Column(Integer)
    price_per_night_usd = Column(Float)
    price_tier = Column(Text)
    amenities = Column(Text)  # JSON array
    url = Column(Text)

    destination = relationship("Destination", back_populates="accommodations")


class Attraction(Base):
    __tablename__ = "attractions"

    id = Column(Integer, primary_key=True)
    destination_id = Column(Integer, ForeignKey("destinations.id"), nullable=False)
    source = Column(Text)
    name = Column(Text, nullable=False)
    name_ko = Column(Text)
    category = Column(Text)  # nature, culture, adventure, food, nightlife, shopping, relaxation
    rating = Column(Float)
    review_count = Column(Integer)
    price_usd = Column(Float, default=0)
    description = Column(Text)
    url = Column(Text)

    destination = relationship("Destination", back_populates="attractions")


class Restaurant(Base):
    __tablename__ = "restaurants"

    id = Column(Integer, primary_key=True)
    destination_id = Column(Integer, ForeignKey("destinations.id"), nullable=False)
    source = Column(Text)
    name = Column(Text, nullable=False)
    cuisine_type = Column(Text)
    rating = Column(Float)
    review_count = Column(Integer)
    price_level = Column(Text)  # $, $$, $$$, $$$$
    url = Column(Text)

    destination = relationship("Destination", back_populates="restaurants")


class Flight(Base):
    __tablename__ = "flights"

    id = Column(Integer, primary_key=True)
    destination_id = Column(Integer, ForeignKey("destinations.id"), nullable=False)
    origin = Column(Text, nullable=False)  # ICN, PUS, CJU
    avg_price_usd = Column(Float)
    min_price_usd = Column(Float)
    flight_hours = Column(Float)
    collected_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    destination = relationship("Destination", back_populates="flights")


class DestinationScore(Base):
    __tablename__ = "destination_scores"

    id = Column(Integer, primary_key=True)
    destination_id = Column(Integer, ForeignKey("destinations.id"), nullable=False)
    dimension = Column(Text, nullable=False)  # adventure, relaxation, culture, food, nightlife, nature, budget, luxury
    score = Column(Float, nullable=False)  # 0.0 - 1.0

    destination = relationship("Destination", back_populates="scores")
