from pydantic import BaseModel, Field


class MemoryItemCreateRequest(BaseModel):
    user_id: str = Field(min_length=1)
    workspace: str = Field(min_length=1)
    kind: str = Field(min_length=1)
    source: str = Field(min_length=1)
    summary: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1)
    sensitivity: str = Field(default="internal")
    is_pinned: bool = False
    confidence: float = Field(default=0.7, ge=0.0, le=1.0)


class MemoryItemRead(BaseModel):
    id: str
    user_id: str
    workspace: str
    kind: str
    source: str
    summary: str
    content: str
    sensitivity: str
    is_pinned: bool
    confidence: float


class MemoryListResponse(BaseModel):
    items: list[MemoryItemRead]


class MemoryDeleteRequest(BaseModel):
    user_id: str
    workspace: str
