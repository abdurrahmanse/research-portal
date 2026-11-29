"""What other modules may use.

Every project-related module must take its access checks from here.
"""

from app.modules.research.activity import record_change, record_page
from app.modules.research.lookups import (
    Brief,
    active_ids,
    briefs,
    counts_by_department_and_program,
    enrollment_ids_of_project,
    mark_completed,
    projects_of_student,
    scoped_page,
    search,
    statistics,
)
from app.modules.research.models import PROJECT_STATUSES, ResearchProject
from app.modules.research.policy import (
    DecisionAuthority,
    can_edit,
    decision_authority,
    is_supervised_by,
    manages_department,
    manages_scope,
    require_edit,
    require_manage,
    require_view,
    visible_enrollment_ids,
    visible_ids,
    visible_student_ids,
)
from app.modules.research.records import Filters, present

__all__ = [
    "PROJECT_STATUSES",
    "Brief",
    "DecisionAuthority",
    "Filters",
    "ResearchProject",
    "active_ids",
    "briefs",
    "can_edit",
    "counts_by_department_and_program",
    "decision_authority",
    "enrollment_ids_of_project",
    "is_supervised_by",
    "manages_department",
    "manages_scope",
    "mark_completed",
    "present",
    "projects_of_student",
    "record_change",
    "record_page",
    "require_edit",
    "require_manage",
    "require_view",
    "scoped_page",
    "search",
    "statistics",
    "visible_enrollment_ids",
    "visible_ids",
    "visible_student_ids",
]
