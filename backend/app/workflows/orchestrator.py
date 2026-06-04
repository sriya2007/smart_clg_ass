"""
LangGraph workflow for multi-agent orchestration
"""
from typing import Dict, List, Any, Optional
import logging
from datetime import datetime

from langgraph.graph import StateGraph, END
from langgraph.graph.graph import CompiledGraph

from app.agents import get_agent
from app.agents.router_agent import RouterAgent

logger = logging.getLogger(__name__)


class CampusAssistantWorkflow:
    """
    LangGraph workflow for Smart Campus Assistant
    Orchestrates query routing and multi-agent processing
    """
    
    def __init__(self):
        """Initialize workflow"""
        self.router = RouterAgent()
        self.graph = self._build_graph()
    
    def _build_graph(self) -> CompiledGraph:
        """Build the LangGraph workflow"""
        
        # Define the state schema
        graph = StateGraph(dict)
        
        # Define nodes
        graph.add_node("router", self._route_query)
        graph.add_node("academic_agent", self._process_academic)
        graph.add_node("event_agent", self._process_event)
        graph.add_node("club_agent", self._process_club)
        graph.add_node("hostel_agent", self._process_hostel)
        graph.add_node("faq_agent", self._process_faq)
        graph.add_node("combine_responses", self._combine_responses)
        
        # Define entry point
        graph.set_entry_point("router")
        
        # Define edges from router
        graph.add_conditional_edges(
            "router",
            self._decide_next_step,
            {
                "academic": "academic_agent",
                "event": "event_agent",
                "club": "club_agent",
                "hostel": "hostel_agent",
                "faq": "faq_agent",
            }
        )
        
        # All agents lead to combine
        graph.add_edge("academic_agent", "combine_responses")
        graph.add_edge("event_agent", "combine_responses")
        graph.add_edge("club_agent", "combine_responses")
        graph.add_edge("hostel_agent", "combine_responses")
        graph.add_edge("faq_agent", "combine_responses")
        
        # Combine leads to end
        graph.add_edge("combine_responses", END)
        
        # Compile the graph
        return graph.compile()
    
    def _route_query(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Route the incoming query"""
        logger.info(f"Routing query: {state.get('query', '')[:50]}...")
        
        routing = self.router.detect_intent(state["query"])
        state["routing"] = routing
        state["primary_agent"] = routing["primary_agent"]
        state["secondary_agents"] = routing["secondary_agents"]
        
        return state
    
    def _decide_next_step(self, state: Dict[str, Any]) -> str:
        """Decide which agent to route to"""
        return state.get("primary_agent", "faq")
    
    def _process_agent(
        self,
        state: Dict[str, Any],
        agent_type: str
    ) -> Dict[str, Any]:
        """Generic agent processing function"""
        try:
            agent = get_agent(agent_type)
            
            result = agent.process_query(
                query=state["query"],
                conversation_history=state.get("conversation_history"),
                user_context=state.get("user_context")
            )
            
            # Store primary response
            if agent_type == state.get("primary_agent"):
                state["primary_response"] = result
            else:
                if "secondary_responses" not in state:
                    state["secondary_responses"] = []
                state["secondary_responses"].append(result)
            
            return state
            
        except Exception as e:
            logger.error(f"Error processing with {agent_type}: {str(e)}")
            state["error"] = str(e)
            return state
    
    def _process_academic(self, state: Dict[str, Any]) -> Dict[str, Any]:
        return self._process_agent(state, "academic")
    
    def _process_event(self, state: Dict[str, Any]) -> Dict[str, Any]:
        return self._process_agent(state, "event")
    
    def _process_club(self, state: Dict[str, Any]) -> Dict[str, Any]:
        return self._process_agent(state, "club")
    
    def _process_hostel(self, state: Dict[str, Any]) -> Dict[str, Any]:
        return self._process_agent(state, "hostel")
    
    def _process_faq(self, state: Dict[str, Any]) -> Dict[str, Any]:
        return self._process_agent(state, "faq")
    
    def _combine_responses(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Combine responses from agents"""
        primary = state.get("primary_response", {})
        
        # If only one agent, return its response
        if not state.get("secondary_agents"):
            state["final_response"] = primary.get("response", "No response")
            state["sources"] = primary.get("sources", [])
            return state
        
        # If multiple agents, combine responses
        responses = [primary] + state.get("secondary_responses", [])
        
        # Build combined response
        combined_parts = []
        all_sources = []
        
        for resp in responses:
            if resp.get("success"):
                agent_name = resp.get("agent_type", "Unknown")
                combined_parts.append(f"\n**{agent_name.title()} Information:**\n{resp.get('response', '')}")
                all_sources.extend(resp.get("sources", []))
        
        state["final_response"] = "\n".join(combined_parts) if combined_parts else "No response"
        state["sources"] = all_sources
        state["multiple_agents_used"] = True
        
        return state
    
    def invoke(self, input_state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run the workflow
        
        Args:
            input_state: Initial state with query and context
            
        Returns:
            Final state with response
        """
        try:
            # Add metadata if not present
            if "timestamp" not in input_state:
                input_state["timestamp"] = datetime.utcnow().isoformat()
            
            # Run the graph
            output = self.graph.invoke(input_state)
            
            # Log execution
            logger.info(
                f"Workflow completed for query: {input_state.get('query', '')[:50]}... "
                f"Primary agent: {output.get('primary_agent')}"
            )
            
            return output
            
        except Exception as e:
            logger.error(f"Error in workflow execution: {str(e)}")
            return {
                **input_state,
                "final_response": f"Error processing query: {str(e)}",
                "error": str(e),
                "sources": []
            }


# Global workflow instance
_workflow: Optional[CampusAssistantWorkflow] = None


def get_workflow() -> CampusAssistantWorkflow:
    """Get or create workflow instance"""
    global _workflow
    if _workflow is None:
        _workflow = CampusAssistantWorkflow()
    return _workflow


def invoke_workflow(query: str, **kwargs) -> Dict[str, Any]:
    """
    Invoke the workflow with a query
    
    Args:
        query: User query
        **kwargs: Additional context (conversation_history, user_context, etc.)
        
    Returns:
        Response dictionary
    """
    workflow = get_workflow()
    return workflow.invoke({
        "query": query,
        **kwargs
    })
