# Command Reference

Quick reference for all available commands across both projects.

## Backend (language-learning-api)

### Development
```bash
yarn start:dev          # Start in watch mode (auto-reload)
yarn start:debug        # Start with debugger
yarn start              # Start without watch mode
```

### Production
```bash
yarn build              # Compile TypeScript to JavaScript
yarn start:prod         # Run production build
```

### Code Quality
```bash
yarn format             # Format code with Prettier
yarn lint               # Lint and auto-fix with ESLint
```

### Testing
```bash
yarn test               # Run unit tests
yarn test:watch         # Run tests in watch mode
yarn test:cov           # Run tests with coverage
yarn test:e2e           # Run end-to-end tests
yarn test:debug         # Run tests with debugger
```

## Web Frontend (language-learning-web)

### Development
```bash
npm run dev             # Start Next.js dev server (http://localhost:3000)
npm run dev -- -p 3001  # Start on custom port
```

### Production
```bash
npm run build           # Build for production
npm run start           # Start production server
```

### Code Quality
```bash
npm run lint            # Run ESLint
npm run lint -- --fix   # Auto-fix linting issues
```

### Type Checking
```bash
npx tsc --noEmit        # Check TypeScript types without building
```

## Database Commands

### PostgreSQL
```bash
# Access PostgreSQL CLI
psql -U postgres

# Create database
createdb language_learning

# Drop database
dropdb language_learning

# Connect to database
psql -U postgres -d language_learning

# Backup database
pg_dump language_learning > backup.sql

# Restore database
psql language_learning < backup.sql

# List all databases
psql -U postgres -l

# Check if PostgreSQL is running
psql -U postgres -c "SELECT version();"
```

### MongoDB
```bash
# Access MongoDB shell
mongosh

# Show databases
show dbs

# Use database
use language_learning

# Show collections
show collections

# Drop database
use language_learning
db.dropDatabase()

# Check if MongoDB is running
mongosh --eval "db.version()"
```

### Redis
```bash
# Access Redis CLI
redis-cli

# Test connection
redis-cli ping

# Clear all data
redis-cli FLUSHALL

# View all keys
redis-cli KEYS '*'

# Get specific key
redis-cli GET key_name

# Check if Redis is running
redis-cli info server
```

## Git Commands (Recommended)

```bash
# Initialize git repository
git init

# Create .gitignore
cat > .gitignore << EOF
# Environment
.env
.env.local

# Dependencies
node_modules/
.yarn/

# Build output
dist/
build/
.next/

# Logs
*.log
npm-debug.log*
yarn-debug.log*
yarn-error.log*

# OS
.DS_Store
Thumbs.db

# IDE
.vscode/
.idea/
*.swp
*.swo
EOF

# Initial commit
git add .
git commit -m "Initial project setup"

# Create repository on GitHub and push
git remote add origin <your-repo-url>
git branch -M main
git push -u origin main
```

## Docker Commands (Optional)

### Backend Databases with Docker
```bash
# Start all services
docker-compose up -d

# Stop all services
docker-compose down

# View logs
docker-compose logs -f

# Restart a service
docker-compose restart postgres

# View running containers
docker ps
```

### Example docker-compose.yml
```yaml
version: '3.8'

services:
  postgres:
    image: postgres:16
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: password
      POSTGRES_DB: language_learning
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  mongodb:
    image: mongo:7
    ports:
      - "27017:27017"
    volumes:
      - mongo_data:/data/db

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  mongo_data:
  redis_data:
```

### Using Docker for Development
```bash
# Create docker-compose.yml in project root
# Then start all databases
docker-compose up -d

# Check logs
docker-compose logs -f postgres
docker-compose logs -f mongodb
docker-compose logs -f redis

# Stop all
docker-compose down

# Stop and remove volumes (deletes all data)
docker-compose down -v
```

## Useful Development Commands

### Check Ports
```bash
# Check if port is in use (Unix/Mac)
lsof -i :3000

# Check if port is in use (Windows)
netstat -ano | findstr :3000

# Kill process on port (Unix/Mac)
kill -9 $(lsof -t -i:3000)

# Kill process on port (Windows)
# Find PID first, then:
taskkill /PID <PID> /F
```

### Environment Management
```bash
# Copy example env files
cp .env.example .env

# View environment variables
cat .env

# Load environment variables (Unix/Mac)
export $(cat .env | xargs)

# Check if environment variable is set
echo $OPENAI_API_KEY
```

### Package Management
```bash
# Backend - Update all dependencies
yarn upgrade-interactive

# Frontend - Update all dependencies
npm update

# Check for outdated packages
yarn outdated    # Backend
npm outdated     # Frontend

# Install specific version
yarn add package@version
npm install package@version

# Remove package
yarn remove package
npm uninstall package
```

## Deployment Commands

### Railway (Backend)
```bash
# Install Railway CLI
npm install -g @railway/cli

# Login
railway login

# Initialize project
railway init

# Link to existing project
railway link

# Deploy
railway up

# View logs
railway logs

# Open in browser
railway open
```

### Vercel (Frontend)
```bash
# Install Vercel CLI
npm install -g vercel

# Login
vercel login

# Deploy to preview
vercel

# Deploy to production
vercel --prod

# View logs
vercel logs

# List deployments
vercel ls
```

### Render (Backend Alternative)
```bash
# Create render.yaml in project root
# Push to GitHub
# Connect on Render dashboard
```

### Example render.yaml
```yaml
services:
  - type: web
    name: language-learning-api
    env: node
    buildCommand: yarn install && yarn build
    startCommand: yarn start:prod
    envVars:
      - key: NODE_ENV
        value: production
      - key: DATABASE_URL
        fromDatabase:
          name: language_learning_db
          property: connectionString
```

## Monitoring Commands

### OpenAI Usage
```bash
# Check API usage (visit in browser)
open https://platform.openai.com/usage

# Or on Windows
start https://platform.openai.com/usage
```

### Application Health
```bash
# Backend health check
curl http://localhost:3000/api/v1

# Frontend health check
curl http://localhost:3001

# Test WebSocket connection (install wscat first: npm i -g wscat)
wscat -c ws://localhost:3000

# Check API response time
time curl http://localhost:3000/api/v1
```

### Logs
```bash
# Backend logs (if using PM2)
pm2 logs language-learning-api

# Follow backend console
cd language-learning-api
yarn start:dev | tee logs/app.log

# Frontend logs
cd language-learning-web
npm run dev 2>&1 | tee logs/app.log
```

## Quick Troubleshooting

### Clear Everything and Restart
```bash
# Backend
cd language-learning-api
rm -rf node_modules .yarn
yarn install
yarn start:dev

# Frontend
cd language-learning-web
rm -rf node_modules .next
npm install
npm run dev
```

### Reset Databases
```bash
# PostgreSQL
dropdb language_learning
createdb language_learning

# MongoDB
mongosh
use language_learning
db.dropDatabase()

# Redis
redis-cli FLUSHALL
```

### Check Service Status
```bash
# PostgreSQL
pg_isready

# MongoDB
mongosh --eval "db.runCommand({ ping: 1 })"

# Redis
redis-cli ping

# All at once (Unix/Mac)
echo "PostgreSQL:" && pg_isready && \
echo "MongoDB:" && mongosh --quiet --eval "db.runCommand({ ping: 1 })" && \
echo "Redis:" && redis-cli ping
```

## Development Workflow

### Starting a New Feature
```bash
# Create feature branch
git checkout -b feature/user-authentication

# Make changes and test
cd language-learning-api
yarn start:dev

# In another terminal
cd language-learning-web
npm run dev

# Commit when done
git add .
git commit -m "feat: implement user authentication"
git push origin feature/user-authentication
```

### Running Tests Before Commit
```bash
# Backend tests
cd language-learning-api
yarn test
yarn lint

# Frontend tests
cd language-learning-web
npm run lint
npx tsc --noEmit
```

---

**💡 Tip**: Save this file for quick reference during development!
