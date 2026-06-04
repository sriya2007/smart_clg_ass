# Smart Campus Assistant - Windows Setup Script

@echo off
echo 🚀 Smart Campus Assistant - Setup Script (Windows)
echo ============================================================

REM Check Python version
python --version
echo.

REM Setup Backend
echo 📦 Setting up backend...
cd backend

if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

echo Activating virtual environment...
call venv\Scripts\activate

echo Installing dependencies...
pip install -r requirements.txt

echo Copying .env file...
if not exist ".env" (
    copy .env.example .env
    echo ⚠️  Please update .env with your configuration
)

echo ✓ Backend setup complete!

REM Setup Frontend
echo.
echo 📦 Setting up frontend...
cd ..\frontend

if not exist "node_modules" (
    echo Installing npm dependencies...
    call npm install
)

if not exist ".env" (
    echo REACT_APP_API_URL=http://localhost:8000 > .env
)

echo ✓ Frontend setup complete!

echo.
echo ============================================================
echo ✅ Setup Complete!
echo.
echo Next steps:
echo 1. Update backend\.env with your API keys
echo 2. Setup PostgreSQL database
echo 3. Start backend: cd backend ^&^& venv\Scripts\activate ^&^& uvicorn app.main:app --reload
echo 4. Start frontend: cd frontend ^&^& npm start
echo.
pause
