@echo off
echo ====================================
echo Language Learning App - Database Setup
echo ====================================
echo.

echo Checking if Docker Desktop is running...
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Docker Desktop is not running!
    echo.
    echo Please:
    echo 1. Open Docker Desktop from Start Menu
    echo 2. Wait for it to fully start (1-2 minutes)
    echo 3. Run this script again
    echo.
    pause
    exit /b 1
)

echo [OK] Docker Desktop is running!
echo.

echo Starting databases with Docker Compose...
docker-compose up -d

if %errorlevel% neq 0 (
    echo [ERROR] Failed to start databases!
    echo Check the error message above.
    pause
    exit /b 1
)

echo.
echo Waiting for databases to be ready (15 seconds)...
timeout /t 15 /nobreak >nul

echo.
echo ====================================
echo Checking Database Health...
echo ====================================
echo.

echo Testing PostgreSQL...
docker exec language_learning_postgres pg_isready -U postgres
if %errorlevel% equ 0 (
    echo [OK] PostgreSQL is ready!
) else (
    echo [WARNING] PostgreSQL might not be ready yet
)

echo.
echo Testing MongoDB...
docker exec language_learning_mongodb mongosh --eval "db.version()" --quiet
if %errorlevel% equ 0 (
    echo [OK] MongoDB is ready!
) else (
    echo [WARNING] MongoDB might not be ready yet
)

echo.
echo Testing Redis...
docker exec language_learning_redis redis-cli ping
if %errorlevel% equ 0 (
    echo [OK] Redis is ready!
) else (
    echo [WARNING] Redis might not be ready yet
)

echo.
echo ====================================
echo Database Connection Details
echo ====================================
echo.
echo PostgreSQL: postgresql://postgres:password@localhost:5432/language_learning
echo MongoDB:    mongodb://localhost:27017/language_learning
echo Redis:      redis://localhost:6379
echo.
echo ====================================
echo Next Steps
echo ====================================
echo.
echo 1. Get your OpenAI API key from: https://platform.openai.com/api-keys
echo 2. Update .env in language-learning-api folder
echo 3. Update .env.local in language-learning-web folder
echo 4. Run: cd language-learning-api ^&^& yarn start:dev
echo 5. Run: cd language-learning-web ^&^& npm run dev
echo.
echo To view database logs: docker-compose logs -f
echo To stop databases:     docker-compose stop
echo To restart databases:  docker-compose start
echo.
pause
