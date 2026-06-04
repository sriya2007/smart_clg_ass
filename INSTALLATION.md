# Installation and Setup Guide

## 📋 System Requirements

### Minimum Requirements
- **OS**: Windows 10/11, macOS 10.14+, Ubuntu 20.04+
- **CPU**: 2+ cores
- **RAM**: 4GB minimum (8GB recommended)
- **Disk**: 10GB free space
- **Internet**: Broadband connection

### Software Prerequisites
- **Python**: 3.10 or higher
- **Node.js**: 18.0 or higher
- **npm**: 9.0 or higher
- **PostgreSQL**: 12 or higher
- **Redis**: 6.0 or higher (optional)
- **Docker**: 20.10+ (for containerized deployment)

## 🔧 Local Development Setup

### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/smart-campus-assistant.git
cd smart-campus-assistant
```

### Step 2: Backend Setup

#### On Windows:
```batch
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

#### On macOS/Linux:
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Step 3: Configure Backend

Create `.env` file in `backend/`:
```bash
cp .env.example .env
```

Edit `.env` with your settings:
```env
# Database
DATABASE_URL=postgresql://postgres:password@localhost:5432/smart_campus

# LLM
GEMINI_API_KEY=your_gemini_api_key_here

# Other settings...
```

### Step 4: Initialize Database

```bash
# Create database
createdb smart_campus

# Create tables (if using automated migration)
python -m app.core.database
```

### Step 5: Load Sample Documents

```bash
python -c "
from app.rag import get_rag_manager
import os

rag = get_rag_manager()
docs_dir = 'sample_docs'

for doc_file in os.listdir(docs_dir):
    if doc_file.endswith('.txt'):
        # Determine doc type from filename
        if 'academic' in doc_file:
            doc_type = 'academic'
        elif 'event' in doc_file:
            doc_type = 'event'
        elif 'club' in doc_file:
            doc_type = 'club'
        elif 'hostel' in doc_file:
            doc_type = 'hostel'
        else:
            doc_type = 'faq'
        
        file_path = os.path.join(docs_dir, doc_file)
        success, message, _ = rag.add_documents(file_path, doc_type)
        print(f'{doc_file}: {message}')
"
```

### Step 6: Start Backend Server

```bash
# Terminal 1: Backend
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at `http://localhost:8000`

### Step 7: Frontend Setup

Open new terminal:

```bash
cd frontend
npm install
```

Create `.env` file:
```bash
echo "REACT_APP_API_URL=http://localhost:8000" > .env
```

### Step 8: Start Frontend Server

```bash
npm start
```

Frontend will open at `http://localhost:3000`

## 🐳 Docker Setup (Recommended)

### Step 1: Install Docker

- [Docker Desktop](https://www.docker.com/products/docker-desktop)
- [Docker Compose](https://docs.docker.com/compose/install/)

### Step 2: Configure Environment

```bash
cp .env.example .env
# Edit .env with your values
```

### Step 3: Build and Run

```bash
# Build images
docker-compose build

# Run services
docker-compose up -d

# Check status
docker-compose ps
```

### Step 4: Initialize Database

```bash
# Create tables
docker-compose exec backend python -m app.core.database

# Load sample documents
docker-compose exec backend python /app/backend/setup_docs.py
```

### Step 5: Access Services

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **pgAdmin**: http://localhost:5050 (if using docker-compose)

## ✅ Verification

### Backend Health Check

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "project": "Smart Campus Assistant"
}
```

### Agent Status

```bash
curl http://localhost:8000/api/v1/agents/status
```

### API Documentation

Navigate to: http://localhost:8000/docs

## 🆘 Troubleshooting

### Python Not Found
```bash
# On Windows
python --version
python -m pip --version

# On macOS/Linux
python3 --version
python3 -m pip --version
```

### PostgreSQL Connection Error
```bash
# Check PostgreSQL is running
# Windows: Services → PostgreSQL
# macOS: brew services list
# Linux: sudo service postgresql status

# Test connection
psql -U postgres -d smart_campus
```

### Port Already in Use
```bash
# Change port in config
# Backend: uvicorn app.main:app --port 8001
# Frontend: PORT=3001 npm start
```

### Dependencies Installation Error
```bash
# Clear cache and reinstall
pip cache purge
pip install -r requirements.txt --no-cache-dir
```

### ChromaDB Issues
```bash
# Delete and reinitialize
rm -rf ./chroma_data
python -c "from app.rag import get_rag_manager; get_rag_manager()"
```

## 📚 Project Structure Verification

Verify all key files exist:

```bash
# Backend
backend/app/__init__.py
backend/app/main.py
backend/app/models/__init__.py
backend/app/agents/base_agent.py
backend/app/workflows/orchestrator.py
backend/requirements.txt

# Frontend
frontend/src/App.tsx
frontend/src/index.tsx
frontend/src/services/api.ts
frontend/package.json

# Config
.env
docker-compose.yml
```

## 🚀 Next Steps

1. **Explore API Documentation**: Visit `http://localhost:8000/docs`
2. **Test Chat Interface**: Use the chat page at `http://localhost:3000`
3. **Check Dashboard**: View analytics at `http://localhost:3000/?page=dashboard`
4. **Upload Documents**: Test document upload functionality
5. **Review Logs**: Monitor agent execution logs

## 📖 Additional Resources

- [Backend README](./backend/README.md)
- [Frontend README](./frontend/README.md)
- [Architecture Documentation](./ARCHITECTURE.md)
- [Deployment Guide](./DEPLOYMENT.md)
- [API Documentation](http://localhost:8000/docs)

## ❓ FAQ

**Q: How do I reset the database?**
```bash
docker-compose down -v  # Remove volumes
docker-compose up -d    # Recreate
```

**Q: Where are the documents stored?**
- ChromaDB vectors: `./chroma_data/`
- File uploads: `./backend/uploads/`

**Q: How do I add more agents?**
See [Architecture Documentation](./ARCHITECTURE.md)

**Q: Can I use a different LLM?**
Yes, modify `backend/app/agents/base_agent.py`

---

Need help? Check the [main README](./README.md) or create an issue on GitHub.
