from app.modules.authentication.models import Role

DEMO_DOMAIN = "demo.example.edu"
# (address before the @, name, role, department code)
DEMO_ACCOUNTS = [
    ("research.admin", "Dr. Selina Parveen", Role.RESEARCH_ADMINISTRATOR, "ENV"),
    ("coordinator.cse", "Dr. Kamrul Hasan", Role.DEPARTMENT_COORDINATOR, "CSE"),
    ("faculty.cse", "Dr. Nadia Karim", Role.FACULTY, "CSE"),
    ("chair.cse", "Prof. Anisur Rahman", Role.FACULTY, "CSE"),
    ("office", "Mr. Delwar Hossain", Role.RESEARCH_OFFICE_STAFF, "BBA"),
]
