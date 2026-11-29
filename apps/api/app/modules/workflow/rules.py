"""The only place a stage status may change."""

from app.shared.db import conflict

# action -> (allowed current statuses, new status)
TRANSITIONS: dict[str, tuple[frozenset[str], str]] = {
    "submit": (frozenset({"OPEN", "REVISION_REQUIRED"}), "SUBMITTED"),
    "approve": (frozenset({"SUBMITTED"}), "APPROVED"),
    "request_revision": (frozenset({"SUBMITTED"}), "REVISION_REQUIRED"),
    "reject": (frozenset({"SUBMITTED"}), "REJECTED"),
    # Never automatic: needs departmental authority and a reason. Confirm the
    # university's rule for rejected work.
    "reopen": (frozenset({"REJECTED"}), "REVISION_REQUIRED"),
}


def next_status(current: str, action: str) -> str:
    allowed, new = TRANSITIONS[action]
    if current not in allowed:
        readable = current.replace("_", " ").lower()
        raise conflict(f"This stage is {readable}; that action is not possible.")
    return new
