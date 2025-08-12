# app/models/schemas.py
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

class CourseBase(BaseModel):
    name: str
    description: Optional[str] = None

class Course(CourseBase):
    id: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class FileMetadata(BaseModel):
    id: str
    original_name: str
    filename: str
    mimetype: str
    size: int
    section: str
    course_id: str
    uploaded_at: datetime

class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str
    timestamp: Optional[datetime] = None

class ChatRequest(BaseModel):
    message: str
    course_id: str
    conversation_history: List[ChatMessage] = []

class ChatResponse(BaseModel):
    response: str
    sources: List[Dict[str, Any]]
    timestamp: datetime

class SearchRequest(BaseModel):
    query: str
    course_id: str
    limit: int = 5

class SearchResult(BaseModel):
    content: str
    document: str
    section: str
    similarity: float
