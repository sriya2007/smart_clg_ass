"""
Query and Chat API routes
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
import logging
import time

from app.core import get_db
from app.schemas import QueryRequest, RouterResponse, MessageResponse, ConversationResponse
from app.services import MessageService, ConversationService, AgentLogService
from app.workflows import invoke_workflow

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/chat", tags=["chat"])


@router.post("/query", response_model=dict)
async def process_query(
    request: QueryRequest,
    db: Session = Depends(get_db)
):
    """
    Process a user query through the multi-agent system
    
    Args:
        request: Query request with user query and optional context
        db: Database session
        
    Returns:
        Response with answer, agent information, and sources
    """
    try:
        start_time = time.time()
        
        # Get or create conversation
        if request.conversation_id:
            conversation = ConversationService.get_conversation(db, request.conversation_id)
            if not conversation:
                raise HTTPException(status_code=404, detail="Conversation not found")
        else:
            # Create new conversation
            conversation = ConversationService.create_conversation(db)
        
        # Get conversation history
        messages = MessageService.get_conversation_messages(db, conversation.id, limit=10)
        conversation_history = [
            {"role": "user" if i % 2 == 0 else "assistant", "content": msg.user_query if i % 2 == 0 else msg.agent_response}
            for i, msg in enumerate(messages)
        ]
        
        # Invoke workflow
        workflow_result = invoke_workflow(
            query=request.query,
            conversation_history=conversation_history,
            user_context=request.user_context
        )
        
        execution_time = time.time() - start_time
        
        # Extract response data
        final_response = workflow_result.get("final_response", "")
        agent_type = workflow_result.get("primary_agent", "unknown")
        sources = workflow_result.get("sources", [])
        
        # Save message to database
        message = MessageService.create_message(
            db=db,
            conversation_id=conversation.id,
            user_query=request.query,
            agent_response=final_response,
            agent_type=agent_type,
            sources=sources,
            metadata={
                "routing": workflow_result.get("routing"),
                "multiple_agents": workflow_result.get("multiple_agents_used", False),
                "execution_time_ms": int(execution_time * 1000)
            }
        )
        
        # Log agent execution
        AgentLogService.log_execution(
            db=db,
            agent_name=agent_type,
            input_query=request.query,
            output_response=final_response,
            status="success",
            execution_time_ms=int(execution_time * 1000)
        )
        
        # Update conversation title if new
        if not conversation.title and len(request.query) > 5:
            ConversationService.update_conversation(
                db=db,
                conversation_id=conversation.id,
                title=request.query[:50] + "..."
            )
        
        return {
            "success": True,
            "conversation_id": conversation.id,
            "message_id": message.id,
            "response": final_response,
            "primary_agent": agent_type,
            "secondary_agents": workflow_result.get("secondary_agents", []),
            "sources": sources,
            "execution_time_ms": int(execution_time * 1000),
            "confidence": workflow_result.get("routing", {}).get("confidence", 0)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        
        # Log failure
        if 'db' in locals():
            AgentLogService.log_execution(
                db=db,
                agent_name="router",
                input_query=request.query,
                status="failure",
                error_message=str(e)
            )
        
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")


@router.get("/conversations", response_model=dict)
async def get_conversations(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get user conversations"""
    try:
        # In real app, get user_id from auth token
        # For now, using a placeholder
        user_id = 1
        
        conversations = ConversationService.get_user_conversations(db, user_id, skip, limit)
        
        return {
            "success": True,
            "total": len(conversations),
            "conversations": [
                {
                    "id": conv.id,
                    "title": conv.title,
                    "message_count": len(conv.messages),
                    "created_at": conv.created_at,
                    "updated_at": conv.updated_at
                }
                for conv in conversations
            ]
        }
    except Exception as e:
        logger.error(f"Error fetching conversations: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/conversations/{conversation_id}", response_model=dict)
async def get_conversation(
    conversation_id: int,
    db: Session = Depends(get_db)
):
    """Get specific conversation with all messages"""
    try:
        conversation = ConversationService.get_conversation(db, conversation_id)
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        return {
            "success": True,
            "conversation": {
                "id": conversation.id,
                "title": conversation.title,
                "created_at": conversation.created_at,
                "updated_at": conversation.updated_at,
                "messages": [
                    {
                        "id": msg.id,
                        "user_query": msg.user_query,
                        "agent_response": msg.agent_response,
                        "agent_type": msg.agent_type,
                        "sources": msg.source_documents,
                        "created_at": msg.created_at
                    }
                    for msg in conversation.messages
                ]
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching conversation: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/conversations/{conversation_id}/title")
async def update_conversation_title(
    conversation_id: int,
    title: str,
    db: Session = Depends(get_db)
):
    """Update conversation title"""
    try:
        conversation = ConversationService.update_conversation(db, conversation_id, title=title)
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        return {
            "success": True,
            "conversation_id": conversation.id,
            "title": conversation.title
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating conversation: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(
    conversation_id: int,
    db: Session = Depends(get_db)
):
    """Delete a conversation"""
    try:
        conversation = ConversationService.get_conversation(db, conversation_id)
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        db.delete(conversation)
        db.commit()
        
        return {
            "success": True,
            "message": "Conversation deleted"
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting conversation: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
