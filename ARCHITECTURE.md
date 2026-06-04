# Architecture Documentation

## System Design

The Smart Campus Assistant uses a modern microservices architecture with the following components:

### 1. Frontend Layer (React.js)
- **Type**: Single Page Application (SPA)
- **Framework**: React 18 with TypeScript
- **Styling**: Tailwind CSS
- **State Management**: Zustand
- **Communication**: Axios with interceptors

Components:
- ChatPage: Main chat interface
- DashboardPage: Analytics and monitoring
- ConversationList: Sidebar with chat history
- Message: Individual message component
- ChatInput: Message input form
- AgentStatus: Agent health display

### 2. API Layer (FastAPI)
- **Type**: RESTful API
- **Framework**: FastAPI with Pydantic validation
- **Async Support**: Full async/await
- **Documentation**: Auto-generated Swagger UI

Endpoints:
- `/api/v1/chat/*` - Query processing and conversations
- `/api/v1/documents/*` - Document management
- `/api/v1/agents/status` - Agent monitoring
- `/api/v1/analytics` - System analytics

### 3. Agent Layer (LangChain + LangGraph)
- **Agents**: 6 specialized agents + router
- **Orchestration**: LangGraph for workflow management
- **LLM**: Google Gemini API
- **Memory**: Conversation buffering

#### Agent Responsibilities:

```
RouterAgent
├── Intent Detection
├── Agent Selection
└── Response Combination

├── AcademicAgent
│   └── Context: academic_regulations.txt
│
├── EventAgent
│   └── Context: event_calendar.txt
│
├── ClubAgent
│   └── Context: club_directory.txt
│
├── HostelAgent
│   └── Context: hostel_handbook.txt
│
└── FAQAgent
    └── Context: faq.txt
```

### 4. RAG System (ChromaDB + HuggingFace)
- **Vector DB**: ChromaDB
- **Embeddings**: HuggingFace all-MiniLM-L6-v2
- **Chunking**: Recursive text splitter
- **Retrieval**: Similarity search with scoring

### 5. Database Layer (PostgreSQL)
- **Users**: User accounts and profiles
- **Conversations**: Chat history
- **Messages**: Individual messages
- **Documents**: Uploaded documents metadata
- **Logs**: Agent execution logs
- **Analytics**: Event tracking

### 6. Cache Layer (Redis)
- **Purpose**: Session caching, query results
- **TTL**: Configurable per use case
- **Commands**: HSET, GET, SET, DEL

## Data Flow

```
1. User Query
   ↓
2. Frontend sends to API
   ↓
3. Router Agent detects intent
   ↓
4. Retrieve from ChromaDB
   ↓
5. Specialized Agent processes
   ↓
6. LLM generates response
   ↓
7. Store conversation
   ↓
8. Return to Frontend
```

## Agent Processing Pipeline

```
User Input
    ↓
RouterAgent.detect_intent()
    ├── Extract intent keywords
    ├── Select primary agent
    └── Identify secondary agents
    ↓
SpecializedAgent.process_query()
    ├── Retrieve context (RAG)
    ├── Format prompt
    ├── Call LLM
    ├── Parse response
    └── Extract sources
    ↓
Response Combination (if multi-agent)
    ├── Merge responses
    ├── Deduplicate sources
    └── Create combined answer
    ↓
Database Storage
    ├── Store message
    ├── Update conversation
    └── Log execution
    ↓
API Response
```

## LangGraph Workflow

```
graph LR
    A[router] --> B{detect_intent}
    B -->|academic| C[academic_agent]
    B -->|event| D[event_agent]
    B -->|club| E[club_agent]
    B -->|hostel| F[hostel_agent]
    B -->|faq| G[faq_agent]
    C --> H[combine_responses]
    D --> H
    E --> H
    F --> H
    G --> H
    H --> I[END]
```

## Database Schema

```sql
users
├── id (PK)
├── email (UNIQUE)
├── username (UNIQUE)
├── full_name
├── hashed_password
├── is_active
├── is_admin
├── student_id
├── department
├── semester
├── created_at
└── updated_at

conversations
├── id (PK)
├── user_id (FK → users)
├── title
├── summary
├── created_at
└── updated_at

messages
├── id (PK)
├── conversation_id (FK → conversations)
├── user_query (TEXT)
├── agent_response (TEXT)
├── agent_type
├── metadata (JSON)
├── source_documents (JSON)
└── created_at

documents
├── id (PK)
├── filename
├── file_path
├── document_type
├── category
├── content_hash (UNIQUE)
├── uploaded_by_id (FK → users)
├── is_active
├── vector_store_id
├── created_at
└── updated_at

agent_logs
├── id (PK)
├── agent_name
├── input_query
├── output_response
├── status
├── execution_time_ms
├── error_message
├── model_used
├── tokens_used
└── created_at

analytics
├── id (PK)
├── event_type
├── event_data (JSON)
├── user_id (FK → users)
└── created_at
```

## API Response Format

### Query Response
```json
{
  "success": true,
  "conversation_id": 1,
  "message_id": 42,
  "response": "Your answer here...",
  "primary_agent": "academic",
  "secondary_agents": ["faq"],
  "sources": [
    {
      "source": "academic_regulations.txt",
      "relevance": "95.5%",
      "type": "academic"
    }
  ],
  "execution_time_ms": 1250,
  "confidence": 0.92
}
```

### Error Response
```json
{
  "success": false,
  "error": "Error description",
  "status_code": 400
}
```

## Security Model

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │ HTTPS
       ↓
┌─────────────────────┐
│  Nginx (Reverse     │
│  Proxy + SSL/TLS)   │
└──────┬──────────────┘
       │
       ↓
┌─────────────────────┐
│  FastAPI Server     │
│  - CORS             │
│  - JWT Auth         │
│  - Input Validation │
└──────┬──────────────┘
       │
       ├─→ PostgreSQL (SSL)
       ├─→ Redis (Auth)
       └─→ ChromaDB (Local)
```

## Performance Optimization Strategies

### 1. Caching
- Response caching in Redis
- Query result caching
- Embedding caching

### 2. Database
- Connection pooling
- Query optimization
- Index creation

### 3. Frontend
- Lazy loading components
- Code splitting
- Image optimization
- Service workers

### 4. Backend
- Async operations
- Request batching
- Rate limiting
- CDN for static assets

## Scalability Considerations

### Horizontal Scaling
- Multiple backend instances
- Load balancer (Nginx/HAProxy)
- Database replication
- Redis cluster

### Vertical Scaling
- Increase server resources
- Optimize queries
- Increase cache size

### Current Limitations
- Single PostgreSQL instance
- Single Redis instance
- Single ChromaDB instance
- Sequential agent processing

## Future Enhancements

1. **Advanced Features**
   - Real-time notifications
   - Voice input/output
   - Document summarization
   - Sentiment analysis

2. **Performance**
   - Parallel agent processing
   - Response streaming
   - Database sharding
   - Vector store optimization

3. **AI/ML**
   - Fine-tuned models
   - Federated learning
   - Zero-shot learning
   - Few-shot learning

4. **Infrastructure**
   - Kubernetes deployment
   - CI/CD pipeline
   - A/B testing framework
   - Cost optimization
