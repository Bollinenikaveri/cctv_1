"""Report & summary endpoints."""

from fastapi import APIRouter

from modules.summary import build_summary, get_scan_history
from modules import report_generator

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/summary")
async def summary():
    return await build_summary()


@router.get("/scan-history")
async def scan_history(limit: int = 25):
    return {"items": await get_scan_history(limit)}


@router.get("/export/pdf")
async def export_pdf():
    summary = await build_summary()
    return await report_generator.generate_pdf(summary)

