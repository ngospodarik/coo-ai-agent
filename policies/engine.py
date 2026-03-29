from dataclasses import dataclass, field

from policies.risk import PolicyDecision, RiskLevel
from policies.rules import (
    APPROVAL_REQUIRED_ACTION_PREFIXES,
    BLOCKED_ACTION_PREFIXES,
    BLOCKED_TOOL_PREFIXES,
    DRAFT_TOOL_PREFIXES,
    READ_ONLY_TOOL_PREFIXES,
)


@dataclass(slots=True)
class PolicyEvaluation:
    decision: PolicyDecision
    risk_level: RiskLevel
    reasons: list[str] = field(default_factory=list)

    @property
    def approval_required(self) -> bool:
        return self.decision == PolicyDecision.APPROVAL_REQUIRED


class PolicyEngine:
    def evaluate(self, action_type: str, tools: list[str]) -> PolicyEvaluation:
        normalized_action = action_type.strip().lower()
        normalized_tools = [tool.strip().lower() for tool in tools]

        blocked_reasons = self._blocked_reasons(normalized_action, normalized_tools)
        if blocked_reasons:
            return PolicyEvaluation(
                decision=PolicyDecision.BLOCKED,
                risk_level=RiskLevel.CRITICAL,
                reasons=blocked_reasons,
            )

        if self._requires_approval(normalized_action, normalized_tools):
            return PolicyEvaluation(
                decision=PolicyDecision.APPROVAL_REQUIRED,
                risk_level=RiskLevel.HIGH,
                reasons=["Action changes state and must be confirmed by the user."],
            )

        if self._is_read_or_draft_only(normalized_action, normalized_tools):
            return PolicyEvaluation(
                decision=PolicyDecision.ALLOWED,
                risk_level=RiskLevel.LOW,
                reasons=["Action is limited to read-only or draft-safe operations."],
            )

        return PolicyEvaluation(
            decision=PolicyDecision.APPROVAL_REQUIRED,
            risk_level=RiskLevel.MEDIUM,
            reasons=["Unknown action defaults to approval-required mode."],
        )

    def _blocked_reasons(self, action_type: str, tools: list[str]) -> list[str]:
        reasons: list[str] = []

        if any(action_type.startswith(prefix) for prefix in BLOCKED_ACTION_PREFIXES):
            reasons.append("Direct send/delete/publish/transfer actions are blocked by default.")

        if any(any(tool.startswith(prefix) for prefix in BLOCKED_TOOL_PREFIXES) for tool in tools):
            reasons.append("Requested tool is outside the default-safe allowlist.")

        return reasons

    def _requires_approval(self, action_type: str, tools: list[str]) -> bool:
        if any(action_type.startswith(prefix) for prefix in APPROVAL_REQUIRED_ACTION_PREFIXES):
            return True

        for tool in tools:
            if tool.startswith(READ_ONLY_TOOL_PREFIXES):
                continue
            if tool.startswith(DRAFT_TOOL_PREFIXES):
                continue
            return True

        return False

    def _is_read_or_draft_only(self, action_type: str, tools: list[str]) -> bool:
        if action_type.startswith(("read_", "summarize_", "draft_")):
            return True

        return all(
            tool.startswith(READ_ONLY_TOOL_PREFIXES) or tool.startswith(DRAFT_TOOL_PREFIXES)
            for tool in tools
        )
