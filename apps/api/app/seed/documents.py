"""Small, clearly marked PDF files for demo documents."""

from datetime import date, timedelta
from pathlib import Path

from reportlab.pdfgen import canvas

from app.modules.documents import public as documents
from app.modules.research.models import ResearchProject
from app.seed.builder import SeedBuilder, at


def demo_pdf(path: Path, title: str, subtitle: str) -> bytes:
    page = canvas.Canvas(str(path))
    page.setFont("Times-Bold", 14)
    page.drawString(60, 780, "DEMO DOCUMENT (fictitious content)")
    page.setFont("Times-Roman", 12)
    page.drawString(60, 750, subtitle)
    page.drawString(60, 730, title[:90])
    page.save()
    return path.read_bytes()


async def add_document(
    builder: SeedBuilder,
    project: ResearchProject,
    kind: str,
    title: str,
    day: date,
    by: str,
    versions: int = 1,
) -> None:
    item = await documents.new_document(builder.db, project.id, kind, title)
    item.created_at = at(day)
    builder.count("Document")
    temp = builder.root / "seed.tmp.pdf"
    for number in range(versions):
        content = demo_pdf(temp, project.title, f"{title}, version {number + 1}")
        version = await documents.add_version(
            builder.db,
            builder.root,
            item,
            f"{project.code}-{kind.lower()}-v{number + 1}.pdf",
            content,
            by,
        )
        version.created_at = at(day + timedelta(days=number * 9))
        await builder.db.flush()
    temp.unlink(missing_ok=True)
