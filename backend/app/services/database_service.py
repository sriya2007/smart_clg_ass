"""
Database service layer for user operations
"""
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime
import logging

from app.models import User, Conversation, Message, Document, AgentLog, Analytics
from app.schemas import (
    UserCreate, UserUpdate, UserResponse,
    ConversationCreate, ConversationResponse,
    MessageCreate, MessageResponse
)

logger = logging.getLogger(__name__)


class UserService:
    """Service for user operations"""
    
    @staticmethod
    def create_user(db: Session, user: UserCreate) -> User:
        """Create a new user"""
        db_user = User(
            email=user.email,
            username=user.username,
            full_name=user.full_name,
            student_id=user.student_id,
            department=user.department,
            semester=user.semester
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        logger.info(f"Created user: {user.email}")
        return db_user
    
    @staticmethod
    def get_user_by_email(db: Session, email: str) -> Optional[User]:
        """Get user by email"""
        return db.query(User).filter(User.email == email).first()
    
    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
        """Get user by ID"""
        return db.query(User).filter(User.id == user_id).first()
    
    @staticmethod
    def update_user(db: Session, user_id: int, user_update: UserUpdate) -> Optional[User]:
        """Update user information"""
        db_user = UserService.get_user_by_id(db, user_id)
        if not db_user:
            return None
        
        update_data = user_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_user, field, value)
        
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user


class ConversationService:
    """Service for conversation operations"""
    
    @staticmethod
    def create_conversation(db: Session, user_id: int, title: Optional[str] = None) -> Conversation:
        """Create a new conversation"""
        conversation = Conversation(user_id=user_id, title=title)
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
        logger.info(f"Created conversation {conversation.id} for user {user_id}")
        return conversation
    
    @staticmethod
    def get_conversation(db: Session, conversation_id: int) -> Optional[Conversation]:
        """Get conversation by ID"""
        return db.query(Conversation).filter(
            Conversation.id == conversation_id
        ).first()
    
    @staticmethod
    def get_user_conversations(
        db: Session,
        user_id: int,
        skip: int = 0,
        limit: int = 20
    ) -> List[Conversation]:
        """Get user's conversations"""
        return db.query(Conversation).filter(
            Conversation.user_id == user_id
        ).order_by(desc(Conversation.updated_at)).offset(skip).limit(limit).all()
    
    @staticmethod
    def update_conversation(
        db: Session,
        conversation_id: int,
        title: Optional[str] = None,
        summary: Optional[str] = None
    ) -> Optional[Conversation]:
        """Update conversation"""
        conversation = ConversationService.get_conversation(db, conversation_id)
        if not conversation:
            return None
        
        if title:
            conversation.title = title
        if summary:
            conversation.summary = summary
        
        conversation.updated_at = datetime.utcnow()
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
        return conversation


class MessageService:
    """Service for message operations"""
    
    @staticmethod
    def create_message(
        db: Session,
        conversation_id: int,
        user_query: str,
        agent_response: str,
        agent_type: str,
        sources: Optional[List] = None,
        metadata: Optional[dict] = None
    ) -> Message:
        """Create a new message"""
        message = Message(
            conversation_id=conversation_id,
            user_query=user_query,
            agent_response=agent_response,
            agent_type=agent_type,
            source_documents=sources,
            metadata=metadata
        )
        db.add(message)
        db.commit()
        db.refresh(message)
        
        # Update conversation timestamp
        conv = ConversationService.get_conversation(db, conversation_id)
        if conv:
            conv.updated_at = datetime.utcnow()
            db.add(conv)
            db.commit()
        
        return message
    
    @staticmethod
    def get_conversation_messages(
        db: Session,
        conversation_id: int,
        limit: int = 50
    ) -> List[Message]:
        """Get messages from conversation"""
        return db.query(Message).filter(
            Message.conversation_id == conversation_id
        ).order_by(Message.created_at).limit(limit).all()


class DocumentService:
    """Service for document operations"""
    
    @staticmethod
    def create_document(
        db: Session,
        filename: str,
        file_path: str,
        document_type: str,
        category: Optional[str] = None,
        content_hash: str = "",
        uploaded_by_id: Optional[int] = None
    ) -> Document:
        """Create a new document record"""
        document = Document(
            filename=filename,
            file_path=file_path,
            document_type=document_type,
            category=category,
            content_hash=content_hash,
            uploaded_by_id=uploaded_by_id
        )
        db.add(document)
        db.commit()
        db.refresh(document)
        logger.info(f"Created document record: {filename}")
        return document
    
    @staticmethod
    def get_documents_by_type(
        db: Session,
        document_type: str,
        skip: int = 0,
        limit: int = 20
    ) -> List[Document]:
        """Get documents by type"""
        return db.query(Document).filter(
            Document.document_type == document_type,
            Document.is_active == True
        ).order_by(desc(Document.created_at)).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_document_by_hash(db: Session, content_hash: str) -> Optional[Document]:
        """Check if document already exists by hash"""
        return db.query(Document).filter(
            Document.content_hash == content_hash
        ).first()


class AgentLogService:
    """Service for agent logging"""
    
    @staticmethod
    def log_execution(
        db: Session,
        agent_name: str,
        input_query: str,
        output_response: Optional[str] = None,
        status: str = "success",
        execution_time_ms: Optional[int] = None,
        error_message: Optional[str] = None,
        model_used: Optional[str] = None,
        tokens_used: Optional[int] = None
    ) -> AgentLog:
        """Log agent execution"""
        log = AgentLog(
            agent_name=agent_name,
            input_query=input_query,
            output_response=output_response,
            status=status,
            execution_time_ms=execution_time_ms,
            error_message=error_message,
            model_used=model_used,
            tokens_used=tokens_used
        )
        db.add(log)
        db.commit()
        return log
    
    @staticmethod
    def get_agent_logs(
        db: Session,
        agent_name: Optional[str] = None,
        skip: int = 0,
        limit: int = 50
    ) -> List[AgentLog]:
        """Get agent logs"""
        query = db.query(AgentLog)
        if agent_name:
            query = query.filter(AgentLog.agent_name == agent_name)
        return query.order_by(desc(AgentLog.created_at)).offset(skip).limit(limit).all()


class AnalyticsService:
    """Service for analytics"""
    
    @staticmethod
    def track_event(
        db: Session,
        event_type: str,
        event_data: Optional[dict] = None,
        user_id: Optional[int] = None
    ) -> Analytics:
        """Track analytics event"""
        event = Analytics(
            event_type=event_type,
            event_data=event_data,
            user_id=user_id
        )
        db.add(event)
        db.commit()
        return event
    
    @staticmethod
    def get_analytics_summary(db: Session) -> dict:
        """Get analytics summary"""
        total_queries = db.query(AgentLog).count()
        total_users = db.query(User).count()
        total_documents = db.query(Document).filter(Document.is_active == True).count()
        
        # Agent usage
        from sqlalchemy import func
        agent_usage = db.query(
            AgentLog.agent_name,
            func.count(AgentLog.id).label("count")
        ).group_by(AgentLog.agent_name).all()
        
        agent_usage_dict = {agent: count for agent, count in agent_usage}
        
        return {
            "total_queries": total_queries,
            "total_users": total_users,
            "total_documents": total_documents,
            "agent_usage": agent_usage_dict
        }
