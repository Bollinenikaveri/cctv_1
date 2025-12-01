"""Machine learning endpoints."""

from typing import List, Optional

from fastapi import APIRouter
from pydantic import BaseModel

from modules import ml_engine


class FeatureVector(BaseModel):
    default_credentials: bool
    open_ports_count: int
    rtsp_anonymous: bool
    onvif_strength: int
    firmware_age: int
    known_cve_count: int
    service_banner: Optional[str] = None
    weak_protocols: List[str] = []
    attack_surface_score: float
    global_exposure: int


router = APIRouter(prefix="/ml", tags=["ml"])


@router.post("/predict-risk")
async def predict_risk(payload: FeatureVector):
    return await ml_engine.predict_risk(payload.dict())


@router.post("/predict-attack-type")
async def predict_attack_type(payload: FeatureVector):
    return await ml_engine.predict_attack_type(payload.dict())


@router.post("/recommend-fixes")
async def recommend_fixes(payload: FeatureVector):
    return await ml_engine.recommend_fixes(payload.dict())



