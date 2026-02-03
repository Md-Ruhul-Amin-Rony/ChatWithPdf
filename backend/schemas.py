from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import List, Optional

class UserCreate(BaseModel):
    email: EmailStr
    username: str
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    email: str
    username: str
    
    class Config:
        from_attributes = True

class DocumentResponse(BaseModel):
    id: int
    filename: str
    upload_date: datetime
    chunk_count: int
    
    class Config:
        from_attributes = True

class ChatRequest(BaseModel):
    document_id: int
    question: str

class Citation(BaseModel):
    text: str
    page: Optional[int] = None
    score: float

class ChatResponse(BaseModel):
    answer: str
    citations: List[Citation]
    document_id: int

class ChatHistoryResponse(BaseModel):
    question: str
    answer: str
    timestamp: datetime
    
    class Config:
        from_attributes = True
