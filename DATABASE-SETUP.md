# Database Setup Guide

## Option 1: Docker (Recommended - Easiest)

### Step 1: Start Docker Desktop
1. Open Docker Desktop application on Windows
2. Wait for it to fully start (the whale icon should be steady in the system tray)

### Step 2: Start All Databases
Once Docker Desktop is running, open a terminal in the project folder and run:

```bash
cd C:\Users\asus\Desktop\Speak
docker-compose up -d
```

This will start:
- PostgreSQL on port 5432
- MongoDB on port 27017
- Redis on port 6379

### Step 3: Verify Databases Are Running
```bash
docker-compose ps
```

You should see all three services with status "Up" and "healthy".

### Step 4: Test Connections
```bash
# Test PostgreSQL
docker exec -it language_learning_postgres psql -U postgres -c "SELECT version();"

# Test MongoDB
docker exec -it language_learning_mongodb mongosh --eval "db.version()"

# Test Redis
docker exec -it language_learning_redis redis-cli ping
```

### Managing Docker Databases

**View logs:**
```bash
docker-compose logs -f
docker-compose logs -f postgres
docker-compose logs -f mongodb
docker-compose logs -f redis
```

**Stop databases:**
```bash
docker-compose stop
```

**Start databases:**
```bash
docker-compose start
```

**Restart databases:**
```bash
docker-compose restart
```

**Stop and remove (keeps data):**
```bash
docker-compose down
```

**Stop and remove everything including data:**
```bash
docker-compose down -v
```

---

## Option 2: Manual Installation (If Docker Doesn't Work)

### PostgreSQL

**Download:**
1. Go to https://www.postgresql.org/download/windows/
2. Download PostgreSQL 16 installer
3. Run the installer

**During Installation:**
- Password: `password` (or remember what you set)
- Port: `5432` (default)
- Locale: Default

**After Installation:**
1. Open "SQL Shell (psql)" from Start Menu
2. Press Enter for all prompts (uses defaults)
3. Enter password: `password`
4. Create database:
   ```sql
   CREATE DATABASE language_learning;
   ```
5. Verify:
   ```sql
   \l
   ```

**Connection String:**
```
postgresql://postgres:password@localhost:5432/language_learning
```

### MongoDB

**Download:**
1. Go to https://www.mongodb.com/try/download/community
2. Download MongoDB Community Server 7.x for Windows
3. Run the installer

**During Installation:**
- Install as a Service: Yes
- Data Directory: Default
- Log Directory: Default

**After Installation:**
1. Open Command Prompt
2. Test connection:
   ```bash
   mongosh
   ```
3. Create database:
   ```javascript
   use language_learning
   db.test.insertOne({test: "hello"})
   ```

**Connection String:**
```
mongodb://localhost:27017/language_learning
```

### Redis

**Download:**
1. Go to https://github.com/microsoftarchive/redis/releases
2. Download Redis-x64-3.2.100.msi (or latest version)
3. Run the installer

**During Installation:**
- Port: `6379` (default)
- Add to PATH: Yes

**After Installation:**
1. Redis should auto-start as a Windows Service
2. Test connection:
   ```bash
   redis-cli ping
   ```
   Should return: `PONG`

**Connection String:**
```
redis://localhost:6379
```

---

## Connection Strings Summary

Once databases are running (via Docker or manual), use these connection strings:

### Backend (.env)
```env
DATABASE_URL=postgresql://postgres:password@localhost:5432/language_learning
MONGODB_URI=mongodb://localhost:27017/language_learning
REDIS_URL=redis://localhost:6379
```

### Frontend (.env.local)
```env
NEXT_PUBLIC_API_URL=http://localhost:3000/api/v1
NEXT_PUBLIC_SOCKET_URL=http://localhost:3000
NEXT_PUBLIC_OPENAI_API_KEY=your-api-key-here
```

---

## Troubleshooting

### Docker Issues

**"Docker Desktop is not running"**
- Open Docker Desktop from Start Menu
- Wait for it to fully start (1-2 minutes)

**Port Already in Use**
```bash
# Find what's using the port
netstat -ano | findstr :5432
netstat -ano | findstr :27017
netstat -ano | findstr :6379

# Kill the process (replace <PID> with actual PID)
taskkill /PID <PID> /F
```

**Permission Issues**
- Run Command Prompt or PowerShell as Administrator

### Manual Installation Issues

**PostgreSQL Won't Connect**
- Check if service is running: Services → PostgreSQL
- Verify port in postgresql.conf

**MongoDB Won't Start**
- Check if service is running: Services → MongoDB
- Check logs in C:\Program Files\MongoDB\Server\7.0\log

**Redis Won't Start**
- Check if service is running: Services → Redis
- Restart Redis service

---

## Next Steps

After databases are running:
1. Get your OpenAI API key from https://platform.openai.com/api-keys
2. Update `.env` in `language-learning-api` folder
3. Update `.env.local` in `language-learning-web` folder
4. Start the application:
   ```bash
   # Terminal 1
   cd language-learning-api
   yarn start:dev
   
   # Terminal 2
   cd language-learning-web
   npm run dev
   ```
