"""Analytics endpoints."""

from fastapi import APIRouter

from modules import ml_engine

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/ml-insights")
async def ml_insights():
    return await ml_engine.predict_dashboard()


@router.get("/ml-history")
async def ml_history(days: int = 14):
    return await ml_engine.predict_history(days)

