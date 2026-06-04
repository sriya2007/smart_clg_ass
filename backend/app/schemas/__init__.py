"""Pydantic schemas for request/response validation"""
from datetime import datetime
from typing import Optional, List, Any, Dict
from pydantic import BaseModel, EmailStr, Field


# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    username: str
    full_name: Optional[str] = None
    student_id: Optional[str] = None
    department: Optional[str] = None
    semester: Optional[int] = None


class UserCreate(UserBase):
    password: str = Field(..., min_length=8)


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    department: Optional[str] = None
    semester: Optional[int] = None


class UserResponse(UserBase):
    id: int
    is_active: bool
    is_admin: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Message Schemas
class MessageCreate(BaseModel):
    user_query: str
    conversation_id: Optional[int] = None


class MessageResponse(BaseModel):
    id: int
    user_query: str
    agent_response: str
    agent_type: Optional[str] = None
    source_documents: Optional[List[str]] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


# Conversation Schemas
class ConversationCreate(BaseModel):
    title: Optional[str] = None


class ConversationUpdate(BaseModel):
    title: Optional[str] = None
    summary: Optional[str] = None


class ConversationResponse(BaseModel):
    id: int
    title: Optional[str] = None
    summary: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    messages: List[MessageResponse] = []
    
    class Config:
        from_attributes = True


# Query Routing Schema
class QueryRequest(BaseModel):
    query: str
    conversation_id: Optional[int] = None
    user_context: Optional[Dict[str, Any]] = None


class AgentResponse(BaseModel):
    agent_type: str
    response: str
    confidence: float
    sources: List[str] = []
    metadata: Optional[Dict[str, Any]] = None


class RouterResponse(BaseModel):
    primary_agent: str
    secondary_agents: List[str] = []
    combined_response: str
    all_responses: List[AgentResponse] = []
    source_documents: List[str] = []


# Document Upload Schema
class DocumentUpload(BaseModel):
    filename: str
    document_type: str  # academic, event, club, hostel, faq
    category: Optional[str] = None


class DocumentResponse(BaseModel):
    id: int
    filename: str
    document_type: str
    category: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


# Analytics Schema
class AnalyticsEvent(BaseModel):
    event_type: str
    event_data: Optional[Dict[str, Any]] = None


class AnalyticsResponse(BaseModel):
    total_queries: int
    total_users: int
    total_documents: int
    agent_usage: Dict[str, int]
    top_queries: List[str]


# Authentication Schema
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class TokenData(BaseModel):
    email: Optional[str] = None
