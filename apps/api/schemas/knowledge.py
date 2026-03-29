from datetime import datetime

from pydantic import BaseModel, Field


class LocalKnowledgeIngestRequest(BaseModel):
    user_id: str = Field(min_length=1)
    workspace: str = Field(min_length=1)
    root_path: str = Field(min_length=1)


class AppleNotesIngestRequest(BaseModel):
    user_id: str = Field(min_length=1)
    workspace: str = Field(min_length=1)


class OmniFocusIngestRequest(BaseModel):
    user_id: str = Field(min_length=1)
    workspace: str = Field(min_length=1)


class KnowledgeSyncRequest(BaseModel):
    user_id: str = Field(min_length=1)
    workspace: str = Field(min_length=1)


class DocumentRead(BaseModel):
    id: str
    title: str
    source: str
    source_path: str
    checksum: str
    content_length: int
    chunk_count: int
    last_ingested_at: datetime
    updated_at: datetime


class KnowledgeDocumentListResponse(BaseModel):
    items: list[DocumentRead]


class IngestionRunRead(BaseModel):
    id: str
    source: str
    root_path: str
    status: str
    discovered_count: int
    indexed_count: int
    error_message: str | None = None
    started_at: datetime
    finished_at: datetime | None = None


class KnowledgeIngestResponse(BaseModel):
    run: IngestionRunRead
    documents: list[DocumentRead]


class KnowledgeSyncResponse(BaseModel):
    runs: list[IngestionRunRead]
    documents: list[DocumentRead]


class IngestionRunListResponse(BaseModel):
    items: list[IngestionRunRead]


class KnowledgeSearchItem(BaseModel):
    document_id: str
    title: str
    source: str
    source_path: str
    chunk_index: int
    content: str
    score: int


class KnowledgeSearchResponse(BaseModel):
    items: list[KnowledgeSearchItem]
