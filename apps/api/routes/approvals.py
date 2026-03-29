import json
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from apps.api.schemas.approval import (
    ApprovalDecisionRequest,
    ApprovalRead,
    ApprovalRequest,
    PolicyEvaluationRequest,
    PolicyEvaluationResponse,
)
from core.db import get_db
from core.models.approval import Approval, ApprovalRiskLevel, ApprovalStatus
from core.models.common import utcnow
from policies import PolicyDecision, PolicyEngine

router = APIRouter(prefix="/approvals", tags=["approvals"])


def get_policy_engine() -> PolicyEngine:
    return PolicyEngine()


@router.post("/evaluate", response_model=PolicyEvaluationResponse)
def evaluate_policy(
    request: PolicyEvaluationRequest,
    engine: PolicyEngine = Depends(get_policy_engine),
) -> PolicyEvaluationResponse:
    evaluation = engine.evaluate(action_type=request.action_type, tools=request.tools)
    return PolicyEvaluationResponse(
        decision=evaluation.decision.value,
        risk_level=evaluation.risk_level.value,
        approval_required=evaluation.approval_required,
        reasons=evaluation.reasons,
    )


@router.post("", response_model=ApprovalRead, status_code=status.HTTP_201_CREATED)
def create_approval(
    request: ApprovalRequest,
    db: Session = Depends(get_db),
    engine: PolicyEngine = Depends(get_policy_engine),
) -> ApprovalRead:
    evaluation = engine.evaluate(action_type=request.action_type, tools=request.tools)

    if evaluation.decision == PolicyDecision.BLOCKED:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=evaluation.reasons)

    if evaluation.decision == PolicyDecision.ALLOWED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Для этого действия подтверждение не требуется.",
        )

    approval = Approval(
        id=str(uuid4()),
        user_id=request.user_id,
        workspace=request.workspace,
        action_type=request.action_type,
        resource=request.resource,
        reason=request.reason,
        payload_json=json.dumps(request.payload, ensure_ascii=True, sort_keys=True),
        status=ApprovalStatus.PENDING,
        risk_level=ApprovalRiskLevel(evaluation.risk_level.value),
    )
    db.add(approval)
    try:
        db.commit()
        db.refresh(approval)
    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="База данных недоступна для сохранения подтверждения.",
        ) from exc

    return ApprovalRead(
        id=approval.id,
        user_id=approval.user_id,
        workspace=approval.workspace,
        action_type=approval.action_type,
        resource=approval.resource,
        reason=approval.reason,
        payload_json=approval.payload_json,
        status=approval.status.value,
        risk_level=approval.risk_level.value,
    )


@router.post("/{approval_id}/decision", response_model=ApprovalRead)
def decide_approval(
    approval_id: str,
    request: ApprovalDecisionRequest,
    db: Session = Depends(get_db),
) -> ApprovalRead:
    approval = db.get(Approval, approval_id)
    if approval is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Подтверждение не найдено.")

    approval.status = ApprovalStatus(request.status)
    approval.reviewed_at = utcnow()
    db.add(approval)
    try:
        db.commit()
        db.refresh(approval)
    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="База данных недоступна для обновления подтверждения.",
        ) from exc

    return ApprovalRead(
        id=approval.id,
        user_id=approval.user_id,
        workspace=approval.workspace,
        action_type=approval.action_type,
        resource=approval.resource,
        reason=approval.reason,
        payload_json=approval.payload_json,
        status=approval.status.value,
        risk_level=approval.risk_level.value,
    )
