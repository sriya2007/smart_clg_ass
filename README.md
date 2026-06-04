# Smart Campus Assistant - Multi-Agent AI Platform

A production-ready AI-powered campus information platform using Multi-Agent Architecture, RAG (Retrieval-Augmented Generation), LangChain, and LangGraph.

## 🎯 Overview

Smart Campus Assistant is a centralized platform that helps students find accurate information about academic regulations, course schedules, campus events, student clubs, hostel facilities, and university policies through an intelligent multi-agent system.

### Key Features

- **Multi-Agent Architecture**: 6 specialized agents handling different domains
- **RAG Integration**: ChromaDB for document indexing and retrieval
- **LangChain & LangGraph**: Advanced workflow orchestration
- **FastAPI Backend**: High-performance async REST API
- **React Frontend**: Modern, responsive UI with Tailwind CSS
- **Conversation Memory**: Context-aware responses
- **Source Citations**: Track document references
- **Real-time Analytics**: Monitor system performance

## 🏗️ Project Architecture

```
smart-campus-assistant/
├── backend/
│   ├── app/
│   │   ├── agents/              # Specialized agents
│   │   ├── workflows/           # LangGraph orchestration
│   │   ├── rag/                 # RAG implementation
│   │   ├── models/              # Database models
│   │   ├── schemas/             # Pydantic schemas
│   │   ├── services/            # Business logic
│   │   ├── routes/              # API endpoints
│   │   ├── core/                # Configuration
│   │   └── main.py              # FastAPI app
│   ├── sample_docs/             # Sample documents
│   ├── requirements.txt
│   ├── .env.example
│   └── README.md
├── frontend/
│   ├── src/
│   │   ├── components/          # React components
│   │   ├── pages/               # Page components
│   │   ├── services/            # API service
│   │   ├── store/               # State management
│   │   ├── App.tsx
│   │   └── index.tsx
│   ├── public/
│   ├── package.json
│   ├── tailwind.config.js
│   └── README.md
└── README.md
```

## 🤖 Multi-Agent System

### Agents

1. **Academic Agent**
   - Course information and schedules
   - Attendance regulations
   - Exam schedules
   - Academic policies

2. **Event Agent**
   - College events and workshops
   - Seminars and symposiums
   - Sports events
   - Event registration

3. **Club Agent**
   - Student clubs and organizations
   - Membership information
   - Club activities
   - Registration process

4. **Hostel Agent**
   - Hostel facilities and rules
   - Mess timings
   - Room allotment
   - Visitor policies
   - Complaint procedures

5. **FAQ Agent**
   - Scholarships
   - Fees and payment
   - Library services
   - Transport information
   - General FAQs

6. **Router Agent**
   - Query intent detection
   - Intelligent routing
   - Multi-agent coordination

## 🚀 Getting Started

### Prerequisites

- Python 3.10+
- Node.js 18+
- PostgreSQL 12+
- Redis (optional, for caching)
- Google Gemini API Key

### Backend Setup

1. **Clone and navigate to backend:**
```bash
cd backend
```

2. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Configure environment:**
```bash
cp .env.example .env
# Edit .env with your configuration
# Set GEMINI_API_KEY, DATABASE_URL, etc.
```

5. **Initialize database:**
```bash
python -m app.core.database
```

6. **Load sample documents into RAG:**
```bash
python -c "
from app.rag import get_rag_manager
import os

rag = get_rag_manager()
docs_dir = 'sample_docs'

for doc_file in os.listdir(docs_dir):
    if doc_file.endswith('.txt'):
        doc_type = 'academic' if 'academic' in doc_file else \
                   'event' if 'event' in doc_file else \
                   'club' if 'club' in doc_file else \
                   'hostel' if 'hostel' in doc_file else 'faq'
        
        rag.add_documents(
            os.path.join(docs_dir, doc_file),
            doc_type
        )
        print(f'Loaded {doc_file}')
"
```

7. **Run backend server:**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend:**
```bash
cd frontend
```

2. **Install dependencies:**
```bash
npm install
```

3. **Create .env file:**
```bash
REACT_APP_API_URL=http://localhost:8000
```

4. **Start development server:**
```bash
npm start
```

Frontend will be available at `http://localhost:3000`

## 📡 API Endpoints

### Query Processing
- `POST /api/v1/chat/query` - Process user query
- `GET /api/v1/chat/conversations` - List conversations
- `GET /api/v1/chat/conversations/{id}` - Get conversation
- `POST /api/v1/chat/conversations/{id}/title` - Update title
- `DELETE /api/v1/chat/conversations/{id}` - Delete conversation

### Document Management
- `POST /api/v1/documents/upload` - Upload document
- `GET /api/v1/documents/list` - List documents
- `DELETE /api/v1/documents/{id}` - Delete document

### Monitoring
- `GET /health` - Health check
- `GET /api/v1/agents/status` - Agent status
- `GET /api/v1/analytics` - System analytics
- `GET /api/v1/config` - System configuration

## 🗄️ Database Schema

### Tables
- **users** - User accounts and profiles
- **conversations** - Chat conversations
- **messages** - Individual messages
- **documents** - Uploaded campus documents
- **agent_logs** - Agent execution logs
- **analytics** - System analytics events

## 📚 RAG Pipeline

```
Document Upload
    ↓
Text Chunking (1000 tokens, 200 overlap)
    ↓
HuggingFace Embeddings (all-MiniLM-L6-v2)
    ↓
ChromaDB Storage
    ↓
Query Similarity Search
    ↓
LLM Context Generation
    ↓
Response with Sources
```

## 🔧 Configuration

### Key Environment Variables

```
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/smart_campus

# LLM
GEMINI_API_KEY=your_api_key
MODEL_NAME=gemini-pro
TEMPERATURE=0.7

# Embeddings
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
CHUNK_SIZE=1000
CHUNK_OVERLAP=200

# RAG
CHROMA_PERSIST_DIR=./chroma_data
```

## 📊 System Workflow

```
User Query
    ↓
Router Agent (Intent Detection)
    ↓
Identify Primary + Secondary Agents
    ↓
Retrieve Context from ChromaDB
    ↓
Agent Processing (LLM)
    ↓
Response Combination (if multi-agent)
    ↓
Store in Database
    ↓
Return Response + Sources
```

## 🔐 Security

- JWT authentication for API endpoints
- Password hashing with bcrypt
- CORS protection
- Environment-based configuration
- SQL injection prevention (SQLAlchemy ORM)

## 📈 Performance Optimization

- Conversation history caching
- Vector similarity search optimization
- Connection pooling
- Async request handling
- Response streaming

## 🧪 Testing

### Backend Tests
```bash
pytest tests/
pytest tests/ -v --cov=app
```

### Frontend Tests
```bash
npm test
```

## 🚢 Production Deployment

### Backend (Docker)
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Frontend (Docker)
```dockerfile
FROM node:18-alpine

WORKDIR /app
COPY package*.json ./
RUN npm install

COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=0 /app/build /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

### Docker Compose
```yaml
version: '3.8'
services:
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: smart_campus
      POSTGRES_PASSWORD: password
    volumes:
      - postgres_data:/var/lib/postgresql/data

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    depends_on:
      - db
    environment:
      DATABASE_URL: postgresql://postgres:password@db:5432/smart_campus

  frontend:
    build: ./frontend
    ports:
      - "3000:80"
    depends_on:
      - backend

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

volumes:
  postgres_data:
```

## 📝 API Documentation

Visit `http://localhost:8000/docs` for interactive API documentation (Swagger UI).

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details

## 📞 Support

- Documentation: See docs/ folder
- Issues: GitHub Issues
- Email: support@smartcampusassistant.edu

## 🎓 Learning Resources

- [LangChain Documentation](https://python.langchain.com/)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [ChromaDB Documentation](https://docs.trychroma.com/)
- [FastAPI Tutorial](https://fastapi.tiangolo.com/)
- [React Documentation](https://react.dev/)

---

**Version:** 1.0.0  
**Last Updated:** June 2024  
**Status:** Production Ready
