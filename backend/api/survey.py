"""Survey API endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.survey.questions import QUESTIONS
from backend.schemas import SurveyResponse, RecommendationResponse
from backend.engine.recommender import recommend

router = APIRouter(prefix="/api/survey", tags=["survey"])


@router.get("/questions")
def get_questions():
    """Return all survey questions."""
    return {"questions": QUESTIONS}


@router.post("/submit", response_model=RecommendationResponse)
def submit_survey(response: SurveyResponse, db: Session = Depends(get_db)):
    """Submit survey and get recommendations."""
    return recommend(db, response)
