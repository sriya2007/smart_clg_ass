"""Workflows module initialization"""
from app.workflows.orchestrator import (
    CampusAssistantWorkflow,
    get_workflow,
    invoke_workflow
)

__all__ = ["CampusAssistantWorkflow", "get_workflow", "invoke_workflow"]
