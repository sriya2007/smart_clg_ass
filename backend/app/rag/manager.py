"""
RAG (Retrieval-Augmented Generation) implementation using ChromaDB
"""
import os
import hashlib
from typing import List, Tuple, Optional
import logging
from pathlib import Path

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain.schema import Document

from app.core.config import settings

logger = logging.getLogger(__name__)


class RAGManager:
    """
    Manages RAG pipeline: Documents -> Chunking -> Embeddings -> ChromaDB
    """
    
    def __init__(self):
        """Initialize RAG components"""
        self.embeddings = HuggingFaceEmbeddings(
            model_name=settings.EMBEDDING_MODEL
        )
        
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            separators=["\n\n", "\n", " ", ""]
        )
        
        # Ensure persist directory exists
        os.makedirs(settings.CHROMA_PERSIST_DIRECTORY, exist_ok=True)
        
        # Initialize ChromaDB
        self.vectorstore = Chroma(
            collection_name=settings.CHROMA_COLLECTION_NAME,
            embedding_function=self.embeddings,
            persist_directory=settings.CHROMA_PERSIST_DIRECTORY,
            collection_metadata={"hnsw:space": "cosine"}
        )
        
        logger.info("RAG Manager initialized successfully")
    
    def add_documents(
        self,
        file_path: str,
        doc_type: str,
        category: Optional[str] = None,
        metadata_override: Optional[dict] = None
    ) -> Tuple[bool, str, Optional[str]]:
        """
        Add documents to the vector store
        
        Args:
            file_path: Path to the document
            doc_type: Type of document (academic, event, club, hostel, faq)
            category: Document category
            metadata_override: Additional metadata
            
        Returns:
            Tuple of (success, message, collection_id)
        """
        try:
            # Read document
            if not os.path.exists(file_path):
                return False, f"File not found: {file_path}", None
            
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Calculate content hash
            content_hash = hashlib.sha256(content.encode()).hexdigest()
            
            # Split into chunks
            chunks = self.text_splitter.split_text(content)
            
            if not chunks:
                return False, "No content extracted from document", None
            
            # Create documents with metadata
            documents = []
            for i, chunk in enumerate(chunks):
                metadata = {
                    "source": os.path.basename(file_path),
                    "doc_type": doc_type,
                    "category": category or "general",
                    "chunk_index": i,
                    "content_hash": content_hash
                }
                if metadata_override:
                    metadata.update(metadata_override)
                
                doc = Document(page_content=chunk, metadata=metadata)
                documents.append(doc)
            
            # Add to ChromaDB
            ids = self.vectorstore.add_documents(documents)
            
            logger.info(
                f"Added {len(documents)} chunks from {file_path} to vector store"
            )
            
            return True, f"Successfully added {len(documents)} chunks", content_hash
            
        except Exception as e:
            logger.error(f"Error adding documents: {str(e)}")
            return False, f"Error adding documents: {str(e)}", None
    
    def retrieve(
        self,
        query: str,
        k: int = 4,
        doc_type: Optional[str] = None,
        category: Optional[str] = None
    ) -> List[Tuple[Document, float]]:
        """
        Retrieve relevant documents from the vector store
        
        Args:
            query: User query
            k: Number of results to retrieve
            doc_type: Filter by document type
            category: Filter by category
            
        Returns:
            List of (Document, similarity_score) tuples
        """
        try:
            # Build filter if needed
            filter_dict = None
            if doc_type or category:
                filter_dict = {}
                if doc_type:
                    filter_dict["doc_type"] = {"$eq": doc_type}
                if category:
                    filter_dict["category"] = {"$eq": category}
            
            # Retrieve using similarity search with scores
            docs_with_scores = self.vectorstore.similarity_search_with_score(
                query,
                k=k,
                filter=filter_dict if filter_dict else None
            )
            
            return docs_with_scores
            
        except Exception as e:
            logger.error(f"Error retrieving documents: {str(e)}")
            return []
    
    def retrieve_with_context(
        self,
        query: str,
        k: int = 4,
        doc_type: Optional[str] = None
    ) -> str:
        """
        Retrieve documents and format as context string
        
        Args:
            query: User query
            k: Number of results
            doc_type: Filter by document type
            
        Returns:
            Formatted context string
        """
        docs_with_scores = self.retrieve(query, k=k, doc_type=doc_type)
        
        if not docs_with_scores:
            return "No relevant documents found."
        
        context_parts = []
        for i, (doc, score) in enumerate(docs_with_scores, 1):
            source = doc.metadata.get("source", "Unknown")
            context_parts.append(
                f"[Source {i}: {source} (Relevance: {score:.2%})]\n{doc.page_content}"
            )
        
        return "\n\n".join(context_parts)
    
    def get_sources(
        self,
        docs_with_scores: List[Tuple[Document, float]]
    ) -> List[str]:
        """Extract source information from documents"""
        sources = []
        for doc, score in docs_with_scores:
            source_info = {
                "source": doc.metadata.get("source", "Unknown"),
                "relevance": f"{score:.2%}",
                "type": doc.metadata.get("doc_type", "general")
            }
            sources.append(source_info)
        return sources
    
    def clear_collection(self) -> bool:
        """Clear the ChromaDB collection"""
        try:
            # This will delete the collection
            self.vectorstore._client.delete_collection(
                name=settings.CHROMA_COLLECTION_NAME
            )
            # Reinitialize
            self.vectorstore = Chroma(
                collection_name=settings.CHROMA_COLLECTION_NAME,
                embedding_function=self.embeddings,
                persist_directory=settings.CHROMA_PERSIST_DIRECTORY
            )
            logger.info("ChromaDB collection cleared")
            return True
        except Exception as e:
            logger.error(f"Error clearing collection: {str(e)}")
            return False
    
    def persist(self) -> bool:
        """Persist ChromaDB to disk"""
        try:
            self.vectorstore.persist()
            logger.info("ChromaDB persisted to disk")
            return True
        except Exception as e:
            logger.error(f"Error persisting ChromaDB: {str(e)}")
            return False


# Global RAG manager instance
_rag_manager: Optional[RAGManager] = None


def get_rag_manager() -> RAGManager:
    """Get or create RAG manager instance"""
    global _rag_manager
    if _rag_manager is None:
        _rag_manager = RAGManager()
    return _rag_manager
