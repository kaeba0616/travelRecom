"""FastAPI application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.database import init_db
from backend.api.survey import router as survey_router
from backend.api.recommendations import router as recommendations_router
from backend.api.collect import router as collect_router

app = FastAPI(
    title="여행지 추천 API",
    description="설문 기반 맞춤 여행지 추천 서비스",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(survey_router)
app.include_router(recommendations_router)
app.include_router(collect_router)


@app.on_event("startup")
def startup():
    init_db()


@app.get("/")
def root():
    return {"message": "여행지 추천 API", "docs": "/docs"}
