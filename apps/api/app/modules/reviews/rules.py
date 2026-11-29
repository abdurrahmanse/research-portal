"""What each outcome does to a stage and to the proposal under review."""

ACTIONS = {
    "APPROVED": "approve",
    "CONDITIONAL": "approve",
    "REVISION_REQUIRED": "request_revision",
    "REJECTED": "reject",
}


def proposal_status(outcome: str) -> str:
    return "APPROVED" if outcome == "CONDITIONAL" else outcome
