"""Builds student responses with a fixed number of queries."""

import uuid
from collections import defaultdict
from collections.abc import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.academic_structure import public as academic
from app.modules.students.models import Student
from app.modules.students.repository import StudentRepository
from app.modules.students.schemas import EnrollmentOut, StudentOut


async def present(db: AsyncSession, students: Sequence[Student]) -> list[StudentOut]:
    rows = await StudentRepository(db).enrollments_of([s.id for s in students])
    programs = await academic.programs_by_id(db, [e.program_id for e in rows])
    sessions = await academic.session_names(db, [e.session_id for e in rows])
    grouped: defaultdict[uuid.UUID, list[EnrollmentOut]] = defaultdict(list)
    for e in rows:
        grouped[e.student_id].append(
            EnrollmentOut(
                id=e.id,
                student_no=e.student_no,
                program_id=e.program_id,
                program=programs[e.program_id].code,
                level=programs[e.program_id].level,
                session=sessions[e.session_id],
                status=e.status,
            )
        )
    return [
        StudentOut(
            id=s.id,
            name=s.name,
            email=s.email,
            phone=s.phone,
            enrollments=grouped[s.id],
        )
        for s in students
    ]
