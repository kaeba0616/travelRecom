"""Recommendations API endpoints."""

import json

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import Destination

router = APIRouter(prefix="/api", tags=["recommendations"])


@router.get("/destinations")
def list_destinations(db: Session = Depends(get_db)):
    """List all available destinations (countries)."""
    destinations = db.query(Destination).all()
    return {
        "destinations": [
            {
                "id": d.id,
                "name": d.name,
                "name_ko": d.name_ko,
                "region": d.region,
                "major_cities": json.loads(d.major_cities or "[]"),
                "budget_tier": d.budget_tier,
                "climate_type": d.climate_type,
            }
            for d in destinations
        ]
    }
