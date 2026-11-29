"""How a thesis record changes."""

from datetime import date

from app.modules.thesis.models import Thesis
from app.modules.thesis.schemas import ThesisIn


def apply(thesis: Thesis, body: ThesisIn, today: date) -> None:
    for key, value in body.model_dump(exclude={"project_id"}).items():
        setattr(thesis, key, value)
    if body.status != "DRAFT" and thesis.submitted_on is None:
        thesis.submitted_on = today
    if body.status == "PASSED":
        thesis.completed_on = today
