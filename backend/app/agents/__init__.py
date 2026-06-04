"""Agents module initialization"""
from app.agents.base_agent import BaseAgent
from app.agents.specialized_agents import (
    AcademicAgent,
    EventAgent,
    ClubAgent,
    HostelAgent,
    FAQAgent,
    get_agent,
    get_all_agents,
    AGENTS
)

__all__ = [
    "BaseAgent",
    "AcademicAgent",
    "EventAgent",
    "ClubAgent",
    "HostelAgent",
    "FAQAgent",
    "get_agent",
    "get_all_agents",
    "AGENTS"
]
