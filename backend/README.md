"""
Backend README - Smart Campus Assistant API
"""

# Backend - Smart Campus Assistant

High-performance FastAPI backend for the Smart Campus Assistant multi-agent system.

## 📦 Project Structure

```
backend/
├── app/
│   ├── agents/              # Multi-agent implementation
│   │   ├── base_agent.py    # Abstract base agent
│   │   ├── specialized_agents.py  # Domain-specific agents
│   │   └── router_agent.py  # Intent routing
│   │
│   ├── workflows/           # LangGraph orchestration
│   │   └── orchestrator.py  # Workflow engine
│   │
│   ├── rag/                 # RAG implementation
│   │   └── manager.py       # ChromaDB management
│   │
│   ├── models/              # SQLAlchemy models
│   ├── schemas/             # Pydantic schemas
│   ├── services/            # Business logic
│   ├── routes/              # API endpoints
│   ├── core/                # Config & database
│   └── main.py              # FastAPI app
│
├── sample_docs/             # Sample documents
├── uploads/                 # Document uploads
├── chroma_data/             # Vector database
├── requirements.txt
├── .env.example
└── README.md
```

## 🚀 Quick Start

### Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your settings
```

### Running the Server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 🤖 Agents

### Available Agents

1. **Academic Agent** (`academic`)
   - Course schedules and information
   - Exam details and policies
   - Attendance requirements

2. **Event Agent** (`event`)
   - Campus events and activities
   - Workshops and seminars
   - Sports and cultural programs

3. **Club Agent** (`club`)
   - Student organizations
   - Club activities and meetings
   - Membership information

4. **Hostel Agent** (`hostel`)
   - Accommodation details
   - Meal timings
   - Room policies

5. **FAQ Agent** (`faq`)
   - Scholarships and fees
   - Library services
   - General information

6. **Router Agent** (automatic)
   - Detects user intent
   - Routes to appropriate agents
   - Combines multi-agent responses

## 🔌 API Endpoints

### Chat Operations

```
POST   /api/v1/chat/query                    # Process query
GET    /api/v1/chat/conversations            # List conversations
GET    /api/v1/chat/conversations/{id}       # Get conversation
POST   /api/v1/chat/conversations/{id}/title # Update title
DELETE /api/v1/chat/conversations/{id}       # Delete conversation
```

### Document Management

```
POST   /api/v1/documents/upload              # Upload document
GET    /api/v1/documents/list                # List documents
DELETE /api/v1/documents/{id}                # Delete document
```

### System Monitoring

```
GET    /health                               # Health check
GET    /api/v1/agents/status                 # Agent status
GET    /api/v1/analytics                     # System analytics
GET    /api/v1/config                        # Configuration
```

## 🗄️ Database

### Models

- **User**: User accounts and profiles
- **Conversation**: Chat conversations
- **Message**: Individual messages
- **Document**: Uploaded documents
- **AgentLog**: Agent execution logs
- **Analytics**: Event tracking

### Setup

```bash
# Create database
createdb smart_campus

# Initialize tables
python -m app.core.database
```

## 📚 Loading Documents

### Sample Documents

Sample campus documents are included in `sample_docs/`:

- `academic_regulations.txt` - Academic policies
- `event_calendar.txt` - Events schedule
- `club_directory.txt` - Student clubs
- `hostel_handbook.txt` - Hostel rules
- `faq.txt` - Frequently asked questions

### Loading Process

```python
from app.rag import get_rag_manager
import os

rag = get_rag_manager()

for doc_file in os.listdir('sample_docs'):
    if doc_file.endswith('.txt'):
        doc_type = 'academic' if 'academic' in doc_file else 'faq'
        rag.add_documents(f'sample_docs/{doc_file}', doc_type)
```

## 🛠️ Configuration

### Environment Variables

```bash
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/smart_campus

# LLM
GEMINI_API_KEY=your_api_key
MODEL_NAME=gemini-pro
TEMPERATURE=0.7

# RAG
CHROMA_PERSIST_DIR=./chroma_data
CHUNK_SIZE=1000
CHUNK_OVERLAP=200

# Server
DEBUG=True
CORS_ORIGINS=["http://localhost:3000"]
```

## 🔐 Security

- JWT token authentication
- Password hashing (bcrypt)
- CORS protection
- SQL injection prevention (ORM)
- Environment variable management

## 🧪 Testing

### Running Tests

```bash
pytest tests/
pytest tests/ -v --cov=app
```

## 📊 Logging

Logs are configured in `app/main.py`:

```python
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

## 🚀 Performance Tips

1. **Enable Caching**: Use Redis for query caching
2. **Optimize Queries**: Use indexes on frequently queried fields
3. **Batch Operations**: Process multiple documents together
4. **Connection Pooling**: Reuse database connections

## 🆘 Troubleshooting

### Database Connection Error

```bash
# Check PostgreSQL
psql -U postgres -d smart_campus

# Verify DATABASE_URL in .env
```

### API Not Responding

```bash
# Check if server is running
curl http://localhost:8000/health

# View logs
docker-compose logs backend
```

### ChromaDB Issues

```bash
# Reinitialize
rm -rf chroma_data
python -c "from app.rag import get_rag_manager; get_rag_manager()"
```

## 📖 Documentation

- [Main README](../README.md)
- [Architecture](../ARCHITECTURE.md)
- [Deployment](../DEPLOYMENT.md)
- [Installation](../INSTALLATION.md)

## 📞 Support

For issues and questions, refer to the main project documentation.
