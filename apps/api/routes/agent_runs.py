from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from apps.api.schemas.agent_run import (
    DailyBriefRequest,
    DailyBriefResponse,
    MeetingPrepRequest,
    MeetingPrepResponse,
)
from core.audit import try_record_audit_event
from core.config import settings
from core.db import get_db
from core.models.audit_event import AuditEventType
from core.models.memory_item import MemoryKind
from policies import PolicyDecision, PolicyEngine
from services import (
    DailyBriefService,
    FollowUpService,
    KnowledgeService,
    MeetingPrepService,
    MemoryService,
    OpenAIResponsesService,
    ToolContextService,
)
from services.daily_brief_service import DailyBriefProvider
from services.meeting_prep_service import MeetingPrepProvider
from services.tool_context_service import DailyBriefContextSource
from tools import (
    DailyBriefContextCollector,
    DemoCalendarReadTool,
    DemoContactReadTool,
    DemoDocumentReadTool,
    DemoEmailReadTool,
    MeetingPrepContextCollector,
)

router = APIRouter(prefix="/agent-runs", tags=["agent-runs"])


def get_policy_engine() -> PolicyEngine:
    return PolicyEngine()


def get_daily_brief_service() -> DailyBriefService:
    openai_service = OpenAIResponsesService(
        api_key=settings.openai_api_key,
        model=settings.openai_model,
        reasoning_effort=settings.openai_reasoning_effort,
        timeout_seconds=settings.openai_timeout_seconds,
    )
    return DailyBriefService(openai_service=openai_service)


def get_meeting_prep_service() -> MeetingPrepService:
    openai_service = OpenAIResponsesService(
        api_key=settings.openai_api_key,
        model=settings.openai_model,
        reasoning_effort=settings.openai_reasoning_effort,
        timeout_seconds=settings.openai_timeout_seconds,
    )
    return MeetingPrepService(openai_service=openai_service)


def get_tool_context_service() -> ToolContextService:
    daily_brief_collector = DailyBriefContextCollector(
        calendar_tool=DemoCalendarReadTool(),
        email_tool=DemoEmailReadTool(),
    )
    meeting_prep_collector = MeetingPrepContextCollector(
        contact_tool=DemoContactReadTool(),
        document_tool=DemoDocumentReadTool(),
    )
    return ToolContextService(
        collector=daily_brief_collector,
        meeting_prep_collector=meeting_prep_collector,
    )


def get_memory_service() -> MemoryService:
    return MemoryService()


def get_follow_up_service() -> FollowUpService:
    return FollowUpService()


def get_knowledge_service() -> KnowledgeService:
    return KnowledgeService()


def _format_knowledge_item(item) -> str:
    snippet = item.content.replace("\n", " ").strip()
    if len(snippet) > 180:
        snippet = f"{snippet[:177].rstrip()}..."
    return f"{item.title}: {snippet}"


@router.post("/daily-brief", response_model=DailyBriefResponse)
def run_daily_brief(
    request: DailyBriefRequest,
    db: Session = Depends(get_db),
    engine: PolicyEngine = Depends(get_policy_engine),
    daily_brief_service: DailyBriefService = Depends(get_daily_brief_service),
    tool_context_service: ToolContextService = Depends(get_tool_context_service),
    memory_service: MemoryService = Depends(get_memory_service),
    follow_up_service: FollowUpService = Depends(get_follow_up_service),
    knowledge_service: KnowledgeService = Depends(get_knowledge_service),
) -> DailyBriefResponse:
    run_id = str(uuid4())

    try_record_audit_event(
        db,
        actor_id=request.user_id,
        workspace=request.workspace,
        event_type=AuditEventType.USER_REQUEST,
        run_id=run_id,
        summary="Daily brief requested.",
        details={
            "date": request.date,
            "provider": request.provider.value,
            "context_source": request.context_source.value,
            "save_follow_ups": request.save_follow_ups,
        },
    )

    tool_names = []
    if request.context_source in {DailyBriefContextSource.TOOLS, DailyBriefContextSource.HYBRID}:
        tool_names = ["calendar.read.demo", "email.read.demo"]

    evaluation = engine.evaluate(action_type="read_daily_brief", tools=tool_names)
    if evaluation.decision != PolicyDecision.ALLOWED:
        try_record_audit_event(
            db,
            actor_id=request.user_id,
            workspace=request.workspace,
            event_type=AuditEventType.POLICY_BLOCK,
            run_id=run_id,
            summary="Daily brief blocked by policy.",
            details={"reasons": evaluation.reasons},
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Сценарий ежедневного брифа должен оставаться только в режиме чтения.",
        )

    try_record_audit_event(
        db,
        actor_id=request.user_id,
        workspace=request.workspace,
        event_type=AuditEventType.AGENT_DECISION,
        run_id=run_id,
        summary="Daily brief flow approved by policy.",
        details={"decision": evaluation.decision.value, "risk_level": evaluation.risk_level.value},
    )

    try:
        memory_notes = memory_service.get_context_snippets_with_fallback(
            db,
            user_id=request.user_id,
            workspace=request.workspace,
            kind=MemoryKind.PROFILE,
            limit=3,
        )
        retrieval_query = " ".join(
            [
                request.date,
                *request.priorities,
                *request.unanswered_threads,
                *request.notes,
            ]
        ).strip()
        knowledge_items = knowledge_service.search_chunks(
            db,
            user_id=request.user_id,
            workspace=request.workspace,
            query=retrieval_query,
            limit=4,
        )
        knowledge_notes = [f"[Notes] {_format_knowledge_item(item)}" for item in knowledge_items]
        payload, collected_context = tool_context_service.build_daily_brief_input(
            user_id=request.user_id,
            workspace=request.workspace,
            date=request.date,
            source=DailyBriefContextSource(request.context_source.value),
            manual_meetings=request.meetings,
            manual_unanswered_threads=request.unanswered_threads,
            manual_priorities=request.priorities,
            manual_notes=request.notes + memory_notes + knowledge_notes,
        )
        result = daily_brief_service.generate(
            payload,
            provider=DailyBriefProvider(request.provider.value),
        )
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc

    inbox_items_created = 0
    if request.save_follow_ups:
        created_items = follow_up_service.create_items_with_fallback(
            db,
            user_id=request.user_id,
            workspace=request.workspace,
            items=follow_up_service.build_daily_brief_items(
                date=request.date,
                run_id=run_id,
                suggestions=result.follow_ups,
            ),
        )
        inbox_items_created = len(created_items)
        if inbox_items_created:
            try_record_audit_event(
                db,
                actor_id=request.user_id,
                workspace=request.workspace,
                event_type=AuditEventType.FOLLOW_UP_WRITE,
                run_id=run_id,
                summary="Daily brief follow-ups saved.",
                details={"count": inbox_items_created},
            )

    try_record_audit_event(
        db,
        actor_id=request.user_id,
        workspace=request.workspace,
        event_type=AuditEventType.TOOL_RESULT,
        run_id=run_id,
        summary="Daily brief generated.",
        details={
            "provider": request.provider.value,
            "context_source": request.context_source.value,
            "tools_used": collected_context.tool_names,
            "memory_used": len(memory_notes),
            "knowledge_used": len(knowledge_items),
            "focus_items": len(result.focus_items),
            "risks": len(result.risks),
            "follow_ups": len(result.follow_ups),
            "inbox_items_created": inbox_items_created,
        },
    )

    return DailyBriefResponse(
        run_id=run_id,
        provider=request.provider.value,
        context_source=request.context_source.value,
        tools_used=collected_context.tool_names,
        summary=result.summary,
        focus_items=result.focus_items,
        risks=result.risks,
        follow_ups=result.follow_ups,
        inbox_items_created=inbox_items_created,
        knowledge_used=[_format_knowledge_item(item) for item in knowledge_items],
    )


@router.post("/meeting-prep", response_model=MeetingPrepResponse)
def run_meeting_prep(
    request: MeetingPrepRequest,
    db: Session = Depends(get_db),
    engine: PolicyEngine = Depends(get_policy_engine),
    meeting_prep_service: MeetingPrepService = Depends(get_meeting_prep_service),
    tool_context_service: ToolContextService = Depends(get_tool_context_service),
    memory_service: MemoryService = Depends(get_memory_service),
    follow_up_service: FollowUpService = Depends(get_follow_up_service),
    knowledge_service: KnowledgeService = Depends(get_knowledge_service),
) -> MeetingPrepResponse:
    run_id = str(uuid4())

    try_record_audit_event(
        db,
        actor_id=request.user_id,
        workspace=request.workspace,
        event_type=AuditEventType.USER_REQUEST,
        run_id=run_id,
        summary="Meeting prep requested.",
        details={
            "date": request.date,
            "title": request.title,
            "provider": request.provider.value,
            "context_source": request.context_source.value,
            "save_follow_ups": request.save_follow_ups,
        },
    )

    tool_names = []
    if request.context_source in {DailyBriefContextSource.TOOLS, DailyBriefContextSource.HYBRID}:
        tool_names = ["contacts.read.demo", "documents.search.demo"]

    evaluation = engine.evaluate(action_type="read_meeting_prep", tools=tool_names)
    if evaluation.decision != PolicyDecision.ALLOWED:
        try_record_audit_event(
            db,
            actor_id=request.user_id,
            workspace=request.workspace,
            event_type=AuditEventType.POLICY_BLOCK,
            run_id=run_id,
            summary="Meeting prep blocked by policy.",
            details={"reasons": evaluation.reasons},
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Сценарий подготовки ко встрече должен оставаться только в режиме чтения.",
        )

    try:
        project_memory = memory_service.get_context_snippets_with_fallback(
            db,
            user_id=request.user_id,
            workspace=request.workspace,
            kind=MemoryKind.PROJECT,
            limit=3,
        )
        retrieval_query = " ".join(
            [
                request.title,
                request.attendee,
                *request.agenda,
                *request.project_notes,
                *request.open_questions,
            ]
        ).strip()
        knowledge_items = knowledge_service.search_chunks(
            db,
            user_id=request.user_id,
            workspace=request.workspace,
            query=retrieval_query,
            limit=4,
        )
        knowledge_project_notes = [f"[Notes] {_format_knowledge_item(item)}" for item in knowledge_items]
        payload, collected_context = tool_context_service.build_meeting_prep_input(
            user_id=request.user_id,
            workspace=request.workspace,
            date=request.date,
            title=request.title,
            attendee=request.attendee,
            source=DailyBriefContextSource(request.context_source.value),
            manual_agenda=request.agenda,
            manual_attendee_notes=request.attendee_notes,
            manual_project_notes=request.project_notes + project_memory + knowledge_project_notes,
            manual_open_questions=request.open_questions,
        )
        result = meeting_prep_service.generate(
            payload,
            provider=MeetingPrepProvider(request.provider.value),
        )
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc

    inbox_items_created = 0
    if request.save_follow_ups:
        created_items = follow_up_service.create_items_with_fallback(
            db,
            user_id=request.user_id,
            workspace=request.workspace,
            items=follow_up_service.build_meeting_prep_items(
                title=request.title,
                attendee=request.attendee,
                run_id=run_id,
                suggestions=result.suggested_questions,
            ),
        )
        inbox_items_created = len(created_items)
        if inbox_items_created:
            try_record_audit_event(
                db,
                actor_id=request.user_id,
                workspace=request.workspace,
                event_type=AuditEventType.FOLLOW_UP_WRITE,
                run_id=run_id,
                summary="Meeting prep follow-ups saved.",
                details={"count": inbox_items_created},
            )

    try_record_audit_event(
        db,
        actor_id=request.user_id,
        workspace=request.workspace,
        event_type=AuditEventType.TOOL_RESULT,
        run_id=run_id,
        summary="Meeting prep generated.",
        details={
            "provider": request.provider.value,
            "context_source": request.context_source.value,
            "tools_used": collected_context.tool_names,
            "memory_used": len(project_memory),
            "knowledge_used": len(knowledge_items),
            "attendee_brief": len(result.attendee_brief),
            "talking_points": len(result.talking_points),
            "suggested_questions": len(result.suggested_questions),
            "inbox_items_created": inbox_items_created,
        },
    )

    return MeetingPrepResponse(
        run_id=run_id,
        provider=request.provider.value,
        context_source=request.context_source.value,
        tools_used=collected_context.tool_names,
        summary=result.summary,
        attendee_brief=result.attendee_brief,
        talking_points=result.talking_points,
        risks=result.risks,
        suggested_questions=result.suggested_questions,
        inbox_items_created=inbox_items_created,
        knowledge_used=[_format_knowledge_item(item) for item in knowledge_items],
    )
