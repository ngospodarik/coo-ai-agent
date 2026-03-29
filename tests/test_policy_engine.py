from policies import PolicyDecision, PolicyEngine, RiskLevel


def test_read_only_action_is_allowed() -> None:
    engine = PolicyEngine()

    evaluation = engine.evaluate(
        action_type="read_daily_brief",
        tools=["calendar.read.events", "email.read.threads"],
    )

    assert evaluation.decision == PolicyDecision.ALLOWED
    assert evaluation.risk_level == RiskLevel.LOW


def test_unknown_write_like_action_requires_approval() -> None:
    engine = PolicyEngine()

    evaluation = engine.evaluate(
        action_type="calendar.update",
        tools=["calendar.read.events"],
    )

    assert evaluation.decision == PolicyDecision.APPROVAL_REQUIRED
    assert evaluation.risk_level == RiskLevel.HIGH


def test_blocked_action_is_denied() -> None:
    engine = PolicyEngine()

    evaluation = engine.evaluate(
        action_type="send_email",
        tools=["email.send.message"],
    )

    assert evaluation.decision == PolicyDecision.BLOCKED
    assert evaluation.risk_level == RiskLevel.CRITICAL
