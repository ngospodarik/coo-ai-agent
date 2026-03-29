from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

import core.models  # noqa: F401
from apps.api.routes.approvals import create_approval, decide_approval
from apps.api.schemas.approval import ApprovalDecisionRequest, ApprovalRequest
from core.db import Base
from policies import PolicyEngine


def test_create_and_decide_approval() -> None:
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(bind=engine, class_=Session)
    Base.metadata.create_all(bind=engine)

    request = ApprovalRequest(
        user_id="user-1",
        workspace="work",
        action_type="calendar.update",
        resource="meeting:123",
        tools=["calendar.read.events"],
        payload={"title": "Updated title"},
        reason="Need explicit permission before changing the event.",
    )

    with TestingSessionLocal() as db:
        created = create_approval(request=request, db=db, engine=PolicyEngine())
        decided = decide_approval(
            approval_id=created.id,
            request=ApprovalDecisionRequest(status="approved"),
            db=db,
        )

    assert created.status == "pending"
    assert decided.status == "approved"
