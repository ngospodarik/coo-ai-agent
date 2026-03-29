from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from apps.api.schemas.knowledge import (
    AppleNotesIngestRequest,
    DocumentRead,
    IngestionRunListResponse,
    IngestionRunRead,
    KnowledgeDocumentListResponse,
    KnowledgeIngestResponse,
    KnowledgeSearchItem,
    KnowledgeSearchResponse,
    KnowledgeSyncRequest,
    KnowledgeSyncResponse,
    LocalKnowledgeIngestRequest,
    OmniFocusIngestRequest,
)
from core.audit import try_record_audit_event
from core.db import get_db
from core.models.audit_event import AuditEventType
from services import KnowledgeService

router = APIRouter(prefix="/knowledge", tags=["knowledge"])


def get_knowledge_service() -> KnowledgeService:
    return KnowledgeService()


def _serialize_document(item) -> DocumentRead:
    return DocumentRead.model_validate(item, from_attributes=True)


def _serialize_run(item) -> IngestionRunRead:
    return IngestionRunRead.model_validate(item, from_attributes=True)


def _serialize_search_item(item) -> KnowledgeSearchItem:
    return KnowledgeSearchItem(
        document_id=item.document_id,
        title=item.title,
        source=item.source.value,
        source_path=item.source_path,
        chunk_index=item.chunk_index,
        content=item.content,
        score=item.score,
    )


@router.get("/documents", response_model=KnowledgeDocumentListResponse)
def list_documents(
    user_id: str = Query(..., min_length=1),
    workspace: str = Query(..., min_length=1),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    knowledge_service: KnowledgeService = Depends(get_knowledge_service),
) -> KnowledgeDocumentListResponse:
    items = knowledge_service.list_documents(db, user_id=user_id, workspace=workspace, limit=limit)
    return KnowledgeDocumentListResponse(items=[_serialize_document(item) for item in items])


@router.get("/runs", response_model=IngestionRunListResponse)
def list_ingestion_runs(
    user_id: str = Query(..., min_length=1),
    workspace: str = Query(..., min_length=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    knowledge_service: KnowledgeService = Depends(get_knowledge_service),
) -> IngestionRunListResponse:
    items = knowledge_service.list_ingestion_runs(db, user_id=user_id, workspace=workspace, limit=limit)
    return IngestionRunListResponse(items=[_serialize_run(item) for item in items])


@router.get("/search", response_model=KnowledgeSearchResponse)
def search_knowledge(
    user_id: str = Query(..., min_length=1),
    workspace: str = Query(..., min_length=1),
    query: str = Query(..., min_length=1),
    limit: int = Query(5, ge=1, le=20),
    db: Session = Depends(get_db),
    knowledge_service: KnowledgeService = Depends(get_knowledge_service),
) -> KnowledgeSearchResponse:
    items = knowledge_service.search_chunks(
        db,
        user_id=user_id,
        workspace=workspace,
        query=query,
        limit=limit,
    )
    return KnowledgeSearchResponse(items=[_serialize_search_item(item) for item in items])


@router.post("/ingest/apple-notes", response_model=KnowledgeIngestResponse, status_code=status.HTTP_201_CREATED)
def ingest_apple_notes(
    request: AppleNotesIngestRequest,
    db: Session = Depends(get_db),
    knowledge_service: KnowledgeService = Depends(get_knowledge_service),
) -> KnowledgeIngestResponse:
    try:
        summary = knowledge_service.ingest_apple_notes(
            db,
            user_id=request.user_id,
            workspace=request.workspace,
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc

    try_record_audit_event(
        db,
        actor_id=request.user_id,
        workspace=request.workspace,
        event_type=AuditEventType.TOOL_RESULT,
        summary="Синхронизированы заметки из Notes.",
        details={
            "status": summary.run.status.value,
            "discovered_count": summary.run.discovered_count,
            "indexed_count": summary.run.indexed_count,
        },
    )

    return KnowledgeIngestResponse(
        run=_serialize_run(summary.run),
        documents=[_serialize_document(item) for item in summary.documents],
    )


@router.post("/ingest/omnifocus", response_model=KnowledgeIngestResponse, status_code=status.HTTP_201_CREATED)
def ingest_omnifocus(
    request: OmniFocusIngestRequest,
    db: Session = Depends(get_db),
    knowledge_service: KnowledgeService = Depends(get_knowledge_service),
) -> KnowledgeIngestResponse:
    try:
        summary = knowledge_service.ingest_omnifocus(
            db,
            user_id=request.user_id,
            workspace=request.workspace,
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc

    try_record_audit_event(
        db,
        actor_id=request.user_id,
        workspace=request.workspace,
        event_type=AuditEventType.TOOL_RESULT,
        summary="Синхронизированы задачи из OmniFocus.",
        details={
            "status": summary.run.status.value,
            "discovered_count": summary.run.discovered_count,
            "indexed_count": summary.run.indexed_count,
        },
    )

    return KnowledgeIngestResponse(
        run=_serialize_run(summary.run),
        documents=[_serialize_document(item) for item in summary.documents],
    )


@router.post("/sync", response_model=KnowledgeSyncResponse, status_code=status.HTTP_201_CREATED)
def sync_knowledge_sources(
    request: KnowledgeSyncRequest,
    db: Session = Depends(get_db),
    knowledge_service: KnowledgeService = Depends(get_knowledge_service),
) -> KnowledgeSyncResponse:
    try:
        summary = knowledge_service.sync_sources(
            db,
            user_id=request.user_id,
            workspace=request.workspace,
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc

    try_record_audit_event(
        db,
        actor_id=request.user_id,
        workspace=request.workspace,
        event_type=AuditEventType.TOOL_RESULT,
        summary="Синхронизированы источники базы знаний.",
        details={
            "sources": [item.source.value for item in summary.runs],
            "indexed_count": sum(item.indexed_count for item in summary.runs),
            "discovered_count": sum(item.discovered_count for item in summary.runs),
        },
    )

    return KnowledgeSyncResponse(
        runs=[_serialize_run(item) for item in summary.runs],
        documents=[_serialize_document(item) for item in summary.documents],
    )


@router.post("/ingest/local", response_model=KnowledgeIngestResponse, status_code=status.HTTP_201_CREATED)
def ingest_local_notes(
    request: LocalKnowledgeIngestRequest,
    db: Session = Depends(get_db),
    knowledge_service: KnowledgeService = Depends(get_knowledge_service),
) -> KnowledgeIngestResponse:
    try:
        summary = knowledge_service.ingest_local_notes(
            db,
            user_id=request.user_id,
            workspace=request.workspace,
            root_path=request.root_path,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    try_record_audit_event(
        db,
        actor_id=request.user_id,
        workspace=request.workspace,
        event_type=AuditEventType.TOOL_RESULT,
        summary="Переиндексирована база знаний.",
        details={
            "root_path": request.root_path,
            "status": summary.run.status.value,
            "discovered_count": summary.run.discovered_count,
            "indexed_count": summary.run.indexed_count,
        },
    )

    return KnowledgeIngestResponse(
        run=_serialize_run(summary.run),
        documents=[_serialize_document(item) for item in summary.documents],
    )
