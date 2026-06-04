"""
Router Agent for intelligent query routing using LLM
"""
from typing import Dict, List, Any, Optional
import logging
import json

from langchain.chat_models import ChatGoogleGenerativeAI
from langchain.prompts import ChatPromptTemplate

from app.core.config import settings
from app.agents import get_all_agents

logger = logging.getLogger(__name__)


class RouterAgent:
    """
    Routes queries to appropriate specialized agents
    Detects user intent and determines which agents should handle the query
    """
    
    def __init__(self):
        """Initialize router agent"""
        self.llm = ChatGoogleGenerativeAI(
            model=settings.MODEL_NAME,
            google_api_key=settings.GEMINI_API_KEY,
            temperature=0.3,  # Lower temperature for consistent routing
            max_output_tokens=500,
            convert_system_message_to_human=True
        )
        self.agents = get_all_agents()
        self.agent_descriptions = self._build_agent_descriptions()
    
    def _build_agent_descriptions(self) -> str:
        """Build descriptions of available agents"""
        descriptions = []
        for name, agent in self.agents.items():
            descriptions.append(f"- {name}: {agent.description}")
        return "\n".join(descriptions)
    
    def detect_intent(self, query: str) -> Dict[str, Any]:
        """
        Detect user intent and route to appropriate agents
        
        Args:
            query: User query
            
        Returns:
            Dictionary with routing information
        """
        try:
            prompt = ChatPromptTemplate.from_template("""You are a query router for a Smart Campus Assistant.

Available agents:
{agent_descriptions}

Your task is to analyze the user query and determine which agents should handle it.
Respond ONLY with a JSON object in this exact format:
{{
    "primary_agent": "agent_name",
    "secondary_agents": ["agent_name1", "agent_name2"],
    "confidence": 0.95,
    "reasoning": "brief explanation"
}}

Rules:
1. Always return valid JSON
2. primary_agent must be one of: academic, event, club, hostel, faq
3. secondary_agents should be empty list if not needed
4. confidence should be between 0 and 1
5. If query is ambiguous, use secondary_agents

User Query: {query}""")
            
            prompt_value = prompt.format(
                agent_descriptions=self.agent_descriptions,
                query=query
            )
            
            response = self.llm.invoke([{"role": "user", "content": prompt_value}])
            response_text = response.content.strip()
            
            # Parse JSON response
            # Handle potential markdown code blocks
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()
            
            routing_info = json.loads(response_text)
            
            # Validate routing info
            routing_info = self._validate_routing(routing_info)
            
            return routing_info
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing error in router: {str(e)}")
            return self._default_routing(query)
        except Exception as e:
            logger.error(f"Error in router: {str(e)}")
            return self._default_routing(query)
    
    def _validate_routing(self, routing_info: Dict) -> Dict[str, Any]:
        """Validate routing information"""
        valid_agents = list(self.agents.keys())
        
        # Ensure primary_agent is valid
        if routing_info.get("primary_agent") not in valid_agents:
            routing_info["primary_agent"] = "faq"
        
        # Filter secondary agents
        secondary = routing_info.get("secondary_agents", [])
        routing_info["secondary_agents"] = [a for a in secondary if a in valid_agents]
        
        # Ensure confidence is in valid range
        confidence = routing_info.get("confidence", 0.5)
        routing_info["confidence"] = max(0, min(1, confidence))
        
        return routing_info
    
    def _default_routing(self, query: str) -> Dict[str, Any]:
        """Provide default routing when LLM fails"""
        # Simple keyword-based fallback
        query_lower = query.lower()
        
        if any(word in query_lower for word in ["course", "exam", "schedule", "class", "attendance", "gpa", "transcript"]):
            primary = "academic"
        elif any(word in query_lower for word in ["event", "workshop", "seminar", "conference", "sports", "cultural"]):
            primary = "event"
        elif any(word in query_lower for word in ["club", "organization", "student group", "activity"]):
            primary = "club"
        elif any(word in query_lower for word in ["hostel", "dorm", "room", "mess", "visitor", "facility"]):
            primary = "hostel"
        else:
            primary = "faq"
        
        return {
            "primary_agent": primary,
            "secondary_agents": [],
            "confidence": 0.5,
            "reasoning": "Default routing applied"
        }
    
    def get_status(self) -> Dict[str, Any]:
        """Get router status"""
        return {
            "agent_name": "router",
            "description": "Query routing and intent detection",
            "available_agents": list(self.agents.keys()),
            "status": "active",
            "model": settings.MODEL_NAME
        }
