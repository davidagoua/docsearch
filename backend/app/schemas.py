from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class DocumentCreate(BaseModel):
    name: str
    author: str


class DocumentResponse(BaseModel):
    id: int
    name: str
    author: str
    file_path: str
    upload_date: datetime
    indexed: bool

    class Config:
        from_attributes = True


class SearchResult(BaseModel):
    id: int
    name: str
    author: str
    upload_date: datetime
    content_snippet: Optional[str] = None
    score: Optional[float] = None


class SearchResponse(BaseModel):
    query: str
    results: list[SearchResult]
    total: int
    processing_time_ms: int
