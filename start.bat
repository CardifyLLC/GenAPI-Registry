@echo off
title GenAPI Registry - Launcher
color 0A
cd /d "%~dp0"

echo.
echo  ============================================
echo   GenAPI Registry - One-Click Launcher
echo  ============================================
echo.

:: -----------------------------------------------------------
:: 1. Check if Docker Desktop is running; start it if not
:: -----------------------------------------------------------
echo [1/6] Checking Docker Desktop...
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo        Docker is not running. Starting Docker Desktop...
    start "" "C:\Program Files\Docker\Docker\Docker Desktop.exe"
    echo        Waiting for Docker to start (this may take 30-60 seconds^)...
    :wait_docker
    timeout /t 5 /nobreak >nul
    docker info >nul 2>&1
    if %errorlevel% neq 0 goto wait_docker
    echo        Docker Desktop is ready!
) else (
    echo        Docker Desktop is already running.
)
echo.

:: -----------------------------------------------------------
:: 2. Start PostgreSQL container
:: -----------------------------------------------------------
echo [2/6] Starting PostgreSQL database...
docker-compose up -d db
if %errorlevel% neq 0 (
    echo        ERROR: Failed to start PostgreSQL. Check Docker.
    pause
    exit /b 1
)

:: Wait for PostgreSQL to be healthy
echo        Waiting for PostgreSQL to be ready...
:wait_pg
timeout /t 2 /nobreak >nul
docker-compose exec -T db pg_isready -U genapi -d genapi_registry >nul 2>&1
if %errorlevel% neq 0 goto wait_pg
echo        PostgreSQL is ready!
echo.

:: -----------------------------------------------------------
:: 3. Run database migrations
:: -----------------------------------------------------------
echo [3/6] Running database migrations...
python -m alembic upgrade head
if %errorlevel% neq 0 (
    echo        ERROR: Migration failed. Check database connection.
    pause
    exit /b 1
)
echo        Migrations complete!
echo.

:: -----------------------------------------------------------
:: 4. Sync YAML data into database
:: -----------------------------------------------------------
echo [4/6] Syncing provider data (YAML -^> Database)...
python -m genapi_registry.sync.cli
if %errorlevel% neq 0 (
    echo        WARNING: Sync had errors. Check logs above.
) else (
    echo        Data sync complete!
)
echo.

:: -----------------------------------------------------------
:: 5. Open browser to API docs
:: -----------------------------------------------------------
echo [5/6] Opening API documentation in browser...
start http://localhost:8000/docs
echo.

:: -----------------------------------------------------------
:: 6. Start the API server (foreground - keeps window open)
:: -----------------------------------------------------------
echo [6/6] Starting GenAPI Registry API server...
echo.
echo  ============================================
echo   API running at:  http://localhost:8000
echo   Swagger docs at: http://localhost:8000/docs
echo   ReDoc at:        http://localhost:8000/redoc
echo  ============================================
echo.
echo   Press Ctrl+C to stop the server.
echo.

python -m uvicorn genapi_registry.main:app --host 0.0.0.0 --port 8000 --reload

:: If server stops, offer to shut down DB too
echo.
echo Server stopped.
set /p cleanup="Shut down PostgreSQL too? (y/n): "
if /i "%cleanup%"=="y" (
    echo Stopping PostgreSQL...
    docker-compose down
    echo Done.
)
pause
