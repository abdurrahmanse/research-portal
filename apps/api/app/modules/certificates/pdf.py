"""Renders an issued document from its stored snapshot."""

import io
from typing import Any

from reportlab.graphics import renderPDF
from reportlab.graphics.barcode import qr
from reportlab.graphics.shapes import Drawing
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas

NAVY, GOLD, INK = HexColor("#142D4E"), HexColor("#B68A43"), HexColor("#17243A")
TITLES = {
    "COMPLETION_CERTIFICATE": "Certificate of Research Completion",
    "ENROLLMENT_LETTER": "Research Enrollment Letter",
    "SUPERVISOR_APPLICATION": "Application for Supervisor Appointment",
    "EXTENSION_APPLICATION": "Application for Extension of Research Period",
}
_BODY = {
    "COMPLETION_CERTIFICATE": (
        "This is to certify that {student} (Student ID {student_no}) of the "
        "{program} program, {department}, has successfully completed the research "
        'titled "{title}" under the supervision of {supervisor}.'
    ),
    "ENROLLMENT_LETTER": (
        "This is to confirm that {student} (Student ID {student_no}) of the "
        "{program} program, {department}, is registered for the research titled "
        '"{title}" under the supervision of {supervisor}.'
    ),
    "SUPERVISOR_APPLICATION": (
        "Application to appoint {supervisor} as supervisor of {student} (Student "
        'ID {student_no}), {program}, {department}, for the research "{title}".'
    ),
    "EXTENSION_APPLICATION": (
        "Application to extend the research period of {student} (Student ID "
        '{student_no}), {program}, {department}, for the research "{title}", '
        "supervised by {supervisor}."
    ),
}


def render(
    kind: str,
    serial_no: str,
    issued_on: str,
    snapshot: dict[str, Any],
    verify_url: str,
    revoked: bool,
) -> bytes:
    buffer = io.BytesIO()
    page = canvas.Canvas(buffer, pagesize=A4)
    page.setTitle(f"{TITLES[kind]} {serial_no}")
    width, height = A4
    page.setStrokeColor(GOLD)
    page.setLineWidth(3)
    page.rect(30, 30, width - 60, height - 60)
    page.setFillColor(NAVY)
    page.setFont("Times-Bold", 22)
    page.drawCentredString(width / 2, height - 110, "Research Portal")
    page.setFont("Times-Bold", 17)
    page.drawCentredString(width / 2, height - 160, TITLES[kind])
    page.setFillColor(INK)
    page.setFont("Times-Roman", 13)
    y = height - 230
    for line in simpleSplit(
        _BODY[kind].format(**snapshot), "Times-Roman", 13, width - 150
    ):
        page.drawString(75, y, line)
        y -= 20
    page.setFont("Times-Roman", 11)
    page.drawString(75, y - 30, f"Serial number: {serial_no}")
    page.drawString(75, y - 48, f"Date of issue: {issued_on}")
    page.line(width - 250, 190, width - 75, 190)
    page.drawString(width - 250, 175, "Authorized signature")
    code = qr.QrCodeWidget(verify_url)
    x0, y0, x1, y1 = code.getBounds()
    drawing = Drawing(
        100, 100, transform=[100 / (x1 - x0), 0, 0, 100 / (y1 - y0), 0, 0]
    )
    drawing.add(code)
    renderPDF.draw(drawing, page, 70, 95)
    page.setFont("Times-Roman", 8)
    page.drawString(75, 80, f"Verify: {verify_url}")
    if revoked:
        page.saveState()
        page.translate(width / 2, height / 2)
        page.rotate(40)
        page.setFillColor(HexColor("#A12B2B"))
        page.setFont("Times-Bold", 80)
        page.drawCentredString(0, 0, "REVOKED")
        page.restoreState()
    page.showPage()
    page.save()
    return buffer.getvalue()
