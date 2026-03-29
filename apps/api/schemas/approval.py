from pydantic import BaseModel, Field


class PolicyEvaluationRequest(BaseModel):
    user_id: str = Field(min_length=1)
    workspace: str = Field(min_length=1)
    action_type: str = Field(min_length=1)
    resource: str = Field(min_length=1)
    tools: list[str] = Field(default_factory=list)
    payload: dict = Field(default_factory=dict)


class PolicyEvaluationResponse(BaseModel):
    decision: str
    risk_level: str
    approval_required: bool
    reasons: list[str]


class ApprovalRequest(PolicyEvaluationRequest):
    reason: str = Field(min_length=1)


class ApprovalDecisionRequest(BaseModel):
    status: str = Field(pattern="^(approved|rejected)$")


class ApprovalRead(BaseModel):
    id: str
    user_id: str
    workspace: str
    action_type: str
    resource: str
    reason: str
    payload_json: str
    status: str
    risk_level: str
