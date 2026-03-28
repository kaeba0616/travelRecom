"""Data collection API - lets users trigger Apify collection for a country."""

import json
from fastapi import APIRouter, Depends, BackgroundTasks, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from backend.database import get_db, init_db, SessionLocal
from backend.models import Destination
from backend.data_collection.tripadvisor import DESTINATIONS, collect_destination
from backend.data_collection.collector import ApifyCollector
from backend.etl.pipeline import process_destination

router = APIRouter(prefix="/api/collect", tags=["collect"])

# Track collection status in memory
_status: dict[str, dict] = {}


class CollectRequest(BaseModel):
    country_key: str


@router.get("/available")
def list_available_countries(db: Session = Depends(get_db)):
    """List all available countries and their collection status."""
    collected = {d.name: d.id for d in db.query(Destination).all()}

    countries = []
    for key, info in DESTINATIONS.items():
        countries.append({
            "key": key,
            "name": info["query"],
            "name_ko": info["name_ko"],
            "region": info["region"],
            "major_cities": info.get("major_cities", []),
            "collected": info["query"] in collected,
            "collecting": _status.get(key, {}).get("status") == "collecting",
        })
    return {"countries": countries}


@router.post("/start")
def start_collection(req: CollectRequest, background_tasks: BackgroundTasks):
    """Start data collection for a country (runs in background)."""
    key = req.country_key
    if key not in DESTINATIONS:
        raise HTTPException(status_code=404, detail=f"Unknown country: {key}")

    if _status.get(key, {}).get("status") == "collecting":
        raise HTTPException(status_code=409, detail="Already collecting this country")

    _status[key] = {"status": "collecting", "message": "수집을 시작합니다..."}
    background_tasks.add_task(_run_collection, key)
    return {"status": "started", "country": DESTINATIONS[key]["name_ko"]}


@router.get("/status/{country_key}")
def get_collection_status(country_key: str):
    """Check the collection status for a country."""
    if country_key not in _status:
        return {"status": "idle"}
    return _status[country_key]


def _run_collection(key: str):
    """Background task: collect from Apify + run ETL."""
    try:
        _status[key] = {"status": "collecting", "message": "Apify에서 호텔 데이터 수집 중..."}
        collector = ApifyCollector()
        result = collect_destination(key, collector)

        _status[key] = {"status": "collecting", "message": "데이터 변환 중 (ETL)..."}
        init_db()
        db = SessionLocal()
        try:
            process_destination(db, key)
        finally:
            db.close()

        _status[key] = {
            "status": "done",
            "message": f"완료! 호텔 {result['hotels']}개, 맛집 {result['restaurants']}개, 관광지 {result['attractions']}개",
            "result": result,
        }
    except Exception as e:
        _status[key] = {"status": "error", "message": f"오류: {str(e)}"}
