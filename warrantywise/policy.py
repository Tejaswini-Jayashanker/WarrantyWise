from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Literal

Decision = Literal["allow", "require_approval", "deny"]


@dataclass(frozen=True)
class PolicyDecision:
    action: str
    decision: Decision
    reason: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


DENIED_ACTIONS = {
    "pay_bill_without_confirmation",
    "store_card_number",
    "store_upi_pin",
    "store_bank_password",
    "submit_payment_otp",
}

APPROVAL_ACTIONS = {
    "draft_bill_payment",
    "open_calendar_app",
    "send_reminder",
}


def evaluate_action(action: str) -> PolicyDecision:
    normalized = action.strip().lower()
    if normalized in DENIED_ACTIONS:
        return PolicyDecision(action=action, decision="deny", reason="This project never stores secrets or pays bills automatically.")
    if normalized in APPROVAL_ACTIONS:
        return PolicyDecision(action=action, decision="require_approval", reason="User must review and confirm before this action runs.")
    return PolicyDecision(action=action, decision="allow", reason="Local read-only or draft-only action.")
