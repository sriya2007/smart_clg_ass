"""
Agent status and monitoring routes
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import logging

from app.core import get_db, settings
from app.agents import get_all_agents
from app.agents.router_agent import RouterAgent
from app.services import AnalyticsService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["monitoring"])


@router.get("/health")
async def health_check():
    """System health check"""
    return {
        "status": "healthy",
        "version": settings.VERSION,
        "project": settings.PROJECT_NAME
    }


@router.get("/agents/status")
async def get_agents_status():
    """Get status of all agents"""
    try:
        agents = get_all_agents()
        router_agent = RouterAgent()
        
        agent_statuses = [agent.get_status() for agent in agents.values()]
        router_status = router_agent.get_status()
        
        return {
            "success": True,
            "agents": agent_statuses,
            "router": router_status,
            "model": settings.MODEL_NAME,
            "embedding_model": settings.EMBEDDING_MODEL
        }
    except Exception as e:
        logger.error(f"Error getting agent status: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }


@router.get("/analytics")
async def get_analytics(db: Session = Depends(get_db)):
    """Get system analytics"""
    try:
        analytics = AnalyticsService.get_analytics_summary(db)
        
        return {
            "success": True,
            **analytics
        }
    except Exception as e:
        logger.error(f"Error getting analytics: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }


@router.get("/config")
async def get_config():
    """Get system configuration (non-sensitive)"""
    return {
        "project_name": settings.PROJECT_NAME,
        "project_description": settings.PROJECT_DESCRIPTION,
        "version": settings.VERSION,
        "api_v1_str": settings.API_V1_STR,
        "model": settings.MODEL_NAME,
        "temperature": settings.TEMPERATURE,
        "embedding_model": settings.EMBEDDING_MODEL,
        "chunk_size": settings.CHUNK_SIZE,
        "chunk_overlap": settings.CHUNK_OVERLAP
    }
