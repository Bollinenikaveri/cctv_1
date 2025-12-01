"""Generate PDF/CSV reports."""

from pathlib import Path
from tempfile import NamedTemporaryFile
import csv

from fastapi.responses import FileResponse
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


def _write_section(pdf, title: str, lines: list[str], y: int) -> int:
    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(72, y, title)
    y -= 16
    pdf.setFont("Helvetica", 10)
    for line in lines:
        pdf.drawString(72, y, line)
        y -= 14
        if y < 72:
            pdf.showPage()
            y = 720
    return y - 10


async def generate_pdf(summary: dict) -> FileResponse:
    tmp = NamedTemporaryFile(delete=False, suffix=".pdf")
    pdf = canvas.Canvas(tmp.name, pagesize=letter)
    pdf.setTitle("CCTV VAPT Summary Report")

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(72, 740, "Automated CCTV VAPT Report")
    pdf.setFont("Helvetica", 11)
    pdf.drawString(72, 720, f"Generated: {summary['last_updated']}")
    y = 700

    stats_lines = [
        f"Total Devices: {summary['total_devices']}",
        f"Vulnerable Devices: {summary['vulnerable_devices']}",
        f"Critical Findings: {summary['critical_findings']}",
        f"Average Breach Probability: {summary['breach_probability_avg']}%",
    ]
    y = _write_section(pdf, "Executive Summary", stats_lines, y)

    sev = summary["severity_breakdown"]
    severity_lines = [f"{level}: {count}" for level, count in sev.items()]
    y = _write_section(pdf, "Severity Breakdown", severity_lines, y)

    vuln_lines = []
    for vuln in summary["vulnerabilities"][:10]:
        vuln_lines.append(
            f"{vuln['test_id']} ({vuln['severity']}): {vuln['name']} - Result {vuln['result']}"
        )
    if not vuln_lines:
        vuln_lines = ["No vulnerabilities recorded."]
    y = _write_section(pdf, "Recent Vulnerabilities", vuln_lines, y)

    cve_lines = []
    for cve in summary.get("recent_cves", [])[:10]:
        cve_lines.append(
            f"{cve['cve_id']} (CVSS {cve.get('cvss_score', 'n/a')}): {cve.get('description', '')[:80]}"
        )
    if not cve_lines:
        cve_lines = ["No CVE intelligence ingested."]
    _write_section(pdf, "Recent CVEs", cve_lines, y)

    pdf.save()
    tmp.close()  # Close the file so it can be opened by FileResponse
    return FileResponse(tmp.name, media_type="application/pdf", filename="vapt-report.pdf")


async def export_vulnerability_csv(items: list[dict]) -> Path:
    tmp = NamedTemporaryFile(delete=False, suffix=".csv", mode="w", encoding="utf-8")
    writer = csv.DictWriter(
        tmp,
        fieldnames=[
            "test_id",
            "name",
            "result",
            "severity",
            "owasp_mapping",
            "cctv_top10",
            "tools",
        ],
    )
    writer.writeheader()
    for row in items:
        writer.writerow({**row, "tools": ",".join(row.get("tools", []))})
    tmp.flush()
    tmp.close()  # Close the file so it can be opened by FileResponse
    return Path(tmp.name)

