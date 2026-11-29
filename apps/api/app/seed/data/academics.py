DEPARTMENTS = {
    "CSE": "Computer Science and Engineering",
    "EEE": "Electrical and Electronic Engineering",
    "BBA": "Business Administration",
    "ENV": "Environmental Science",
}
PROGRAMS = [
    ("CSE", "BSC-CSE", "BSc in Computer Science and Engineering", "BACHELOR"),
    ("CSE", "MSC-CSE", "MSc in Computer Science and Engineering", "MASTER"),
    ("CSE", "PHD-CSE", "PhD in Computer Science and Engineering", "PHD"),
    ("EEE", "BSC-EEE", "BSc in Electrical and Electronic Engineering", "BACHELOR"),
    ("EEE", "MSC-EEE", "MSc in Electrical and Electronic Engineering", "MASTER"),
    ("BBA", "BBA", "Bachelor of Business Administration", "BACHELOR"),
    ("BBA", "MBA", "Master of Business Administration", "MASTER"),
    ("ENV", "MSC-ENV", "MSc in Environmental Science", "MASTER"),
    ("ENV", "MPHIL-ENV", "MPhil in Environmental Science", "MPHIL"),
]
# (stage name, stage type, required document). Sample stages: the real ACPC and
# RAC sequence must be confirmed with the university.
_START = [
    ("Proposal submission", "SUBMISSION", "PROPOSAL"),
    ("Proposal presentation", "PRESENTATION", None),
]
_END = [
    ("Thesis submission", "SUBMISSION", "THESIS"),
    ("Final defense", "EVALUATION", None),
    ("Final approval", "APPROVAL", None),
]
TEMPLATES = {
    "BACHELOR": [*_START, ("ACPC review", "COMMITTEE_REVIEW", None), *_END],
    "MASTER": [
        *_START,
        ("ACPC review", "COMMITTEE_REVIEW", None),
        ("RAC approval", "COMMITTEE_REVIEW", None),
        ("Research progress", "PROGRESS", "PROGRESS_REPORT"),
        ("Pre-defense presentation", "PRESENTATION", None),
        *_END,
    ],
}
TEMPLATES["MPHIL"] = TEMPLATES["PHD"] = [
    *TEMPLATES["MASTER"][:5],
    ("Annual research seminar", "PRESENTATION", None),
    *TEMPLATES["MASTER"][5:],
]
