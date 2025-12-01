"""Data export endpoints."""

from fastapi import APIRouter
from fastapi.responses import FileResponse

from core.db import database
from modules import report_generator

router = APIRouter(prefix="/exports", tags=["exports"])


@router.get("/csv/vulnerabilities")
async def export_vulns():
    items = await database.vulnerabilities.find().to_list(1000)
    path = await report_generator.export_vulnerability_csv(items)
    return FileResponse(path, media_type="text/csv", filename="vulnerabilities.csv")

