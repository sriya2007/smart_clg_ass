"""
Base agent class for all specialized agents
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
import logging
from datetime import datetime

from langchain.chat_models import ChatGoogleGenerativeAI
from langchain.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate
from langchain.chains import LLMChain
from langchain.memory import ConversationBufferMemory

from app.core.config import settings
from app.rag import get_rag_manager

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Base class for all agents"""
    
    def __init__(self, agent_name: str, doc_type: str, description: str):
        """
        Initialize base agent
        
        Args:
            agent_name: Name of the agent
            doc_type: Type of documents to retrieve (academic, event, etc.)
            description: Agent description
        """
        self.agent_name = agent_name
        self.doc_type = doc_type
        self.description = description
        
        # Initialize LLM
        self.llm = ChatGoogleGenerativeAI(
            model=settings.MODEL_NAME,
            google_api_key=settings.GEMINI_API_KEY,
            temperature=settings.TEMPERATURE,
            max_output_tokens=settings.MAX_TOKENS,
            convert_system_message_to_human=True
        )
        
        # Memory for conversation context
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True,
            ai_prefix="Assistant",
            human_prefix="User"
        )
        
        # RAG Manager
        self.rag_manager = get_rag_manager()
        
        logger.info(f"Initialized {self.agent_name} agent")
    
    @abstractmethod
    def get_system_prompt(self) -> str:
        """Get the system prompt for this agent"""
        pass
    
    @abstractmethod
    def get_retrieval_categories(self) -> List[str]:
        """Get document categories to search"""
        pass
    
    def process_query(
        self,
        query: str,
        conversation_history: Optional[List[Dict]] = None,
        user_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Process user query and return response
        
        Args:
            query: User query
            conversation_history: Previous messages in conversation
            user_context: User metadata (student info, department, etc.)
            
        Returns:
            Dictionary with response and metadata
        """
        try:
            # Retrieve relevant documents
            context = self.rag_manager.retrieve_with_context(
                query,
                k=4,
                doc_type=self.doc_type
            )
            
            # Get sources
            docs = self.rag_manager.retrieve(query, k=4, doc_type=self.doc_type)
            sources = self.rag_manager.get_sources(docs)
            
            # Build prompt
            prompt_template = self._build_prompt_template()
            
            # Prepare variables
            prompt_vars = {
                "system_prompt": self.get_system_prompt(),
                "context": context,
                "query": query,
                "user_context": self._format_user_context(user_context),
                "chat_history": self._format_chat_history(conversation_history)
            }
            
            # Generate response
            chain = LLMChain(llm=self.llm, prompt=prompt_template)
            response = chain.run(**prompt_vars)
            
            # Store in memory
            self.memory.save_context({"input": query}, {"output": response})
            
            return {
                "success": True,
                "response": response.strip(),
                "agent_type": self.agent_name,
                "sources": sources,
                "context_used": bool(context and context != "No relevant documents found."),
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error in {self.agent_name} processing: {str(e)}")
            return {
                "success": False,
                "response": f"Error processing query: {str(e)}",
                "agent_type": self.agent_name,
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
    
    def _build_prompt_template(self) -> ChatPromptTemplate:
        """Build the prompt template for this agent"""
        system_message = SystemMessagePromptTemplate.from_template(
            "{system_prompt}\n\nRelevant Information:\n{context}\n\nUser Context:\n{user_context}"
        )
        
        human_message = HumanMessagePromptTemplate.from_template(
            "Chat History:\n{chat_history}\n\nUser Query: {query}"
        )
        
        return ChatPromptTemplate.from_messages([system_message, human_message])
    
    def _format_user_context(self, user_context: Optional[Dict]) -> str:
        """Format user context for the prompt"""
        if not user_context:
            return "No user context available"
        
        context_lines = []
        for key, value in user_context.items():
            context_lines.append(f"- {key}: {value}")
        
        return "\n".join(context_lines)
    
    def _format_chat_history(self, history: Optional[List[Dict]]) -> str:
        """Format chat history for the prompt"""
        if not history:
            return "No previous conversation"
        
        history_lines = []
        for msg in history[-5:]:  # Last 5 messages
            role = msg.get("role", "Unknown")
            content = msg.get("content", "")
            history_lines.append(f"{role}: {content}")
        
        return "\n".join(history_lines)
    
    def get_status(self) -> Dict[str, Any]:
        """Get agent status"""
        return {
            "agent_name": self.agent_name,
            "description": self.description,
            "doc_type": self.doc_type,
            "status": "active",
            "model": settings.MODEL_NAME
        }
