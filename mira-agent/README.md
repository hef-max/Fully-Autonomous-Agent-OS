# 🚀 Mira Agent - Professional Setup Guide

## 📁 Project Structure

```
mira-agent/
├── main.py                     # Entry point
├── requirements.txt            # Dependencies
├── docker-compose.yml          # Docker setup
├── .env                        # Environment (copy from .env.example)
├── .env.example               # Template
├── .gitignore
│
├── config/
│   ├── __init__.py
│   └── settings.py            # Configuration management
│
├── agent/
│   ├── __init__.py
│   ├── llm.py                 # LLM clients (Gemini + Groq)
│   ├── router.py              # Request routing
│   ├── executor.py            # Action execution
│   ├── vision.py              # Vision (Moondream)
│   └── cli.py                 # CLI interface
│
├── memory/
│   ├── __init__.py
│   ├── models.py              # SQLAlchemy models
│   ├── database.py            # Database connection
│   └── manager.py             # Memory management
│
├── skills/
│   ├── __init__.py
│   ├── file_ops.py            # File operations
│   ├── browser.py             # Browser automation
│   ├── code_runner.py         # Code execution
│   └── shell.py               # Shell commands
│
└── models/                    # TTS/STT models
```

---

## 🎯 Quick Start (5 Minutes)

### Step 1: Clone/Setup Project

```bash
# Create project directory
mkdir mira-agent
cd mira-agent

# Download all files from outputs/
# (main.py, requirements.txt, docker-compose.yml, etc.)
```

### Step 2: Setup Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your API keys:
nano .env
```

```env
GEMINI_API_KEY=your-gemini-key
GROQ_API_KEY=your-groq-key
MOONDREAM_API_KEY=your-moondream-key
```

### Step 3: Start Database

```bash
# Start PostgreSQL with Docker
docker-compose up -d postgres

# Check if running
docker ps
```

### Step 4: Install Dependencies

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate  # Windows

# Install requirements
pip install -r requirements.txt
```

### Step 5: Run!

```bash
python main.py
```

**Output:**
```
============================================================
🤖 Mira Autonomous Agent
============================================================

📊 Initializing database...
✅ Database tables created
✅ Database initialized successfully

🚀 Starting CLI interface...
✅ Gemini API connected (chat)
✅ Groq API connected (action)

🎤 You: _
```

---

## 🗄️ Database Schema

### Tables Created:

**1. conversations**
- Stores all user/assistant messages
- Indexed by session_id and timestamp
- Full conversation history

**2. actions**
- Logs all action executions
- Tracks success/failure
- Stores parameters and results

**3. agent_states**
- Current agent state per session
- Working directory
- Variables
- Browser status

**4. memories**
- Long-term memory storage
- Key-value pairs
- Importance ranking
- Access tracking

---

## 🐳 Docker Commands

### Start Services:
```bash
# Start all (Postgres + pgAdmin)
docker-compose up -d

# Start only Postgres
docker-compose up -d postgres

# View logs
docker-compose logs -f postgres
```

### Stop Services:
```bash
docker-compose down

# Stop and remove volumes (delete data!)
docker-compose down -v
```

### Database Access:

**1. Via pgAdmin (Web UI):**
```
http://localhost:5050
Email: admin@mira.local
Password: admin
```

**2. Via psql (CLI):**
```bash
docker exec -it mira-postgres psql -U mira_user -d mira_db
```

**3. Via Python:**
```python
from memory import db_manager

with db_manager.get_session() as session:
    # Your queries here
    pass
```

---

## 📦 Key Features

### 1. **Dual LLM System**
```
Simple Chat → Gemini (fast, free)
Complex Actions → Groq (powerful)
```

### 2. **Persistent Memory**
```
PostgreSQL stores:
- All conversations
- Action history
- Agent state
- Long-term memories
```

### 3. **Vision Capability**
```
Moondream API for screen understanding
```

### 4. **Skills System**
```
Modular skills:
- File operations
- Browser automation
- Code execution
- Shell commands
```

---

## 🔧 Configuration

### Database (docker-compose.yml):
```yaml
environment:
  POSTGRES_DB: mira_db
  POSTGRES_USER: mira_user
  POSTGRES_PASSWORD: mira_password
```

### Agent (.env):
```bash
# API Keys
GEMINI_API_KEY=...
GROQ_API_KEY=...
MOONDREAM_API_KEY=...

# Database
DATABASE_URL=postgresql://mira_user:mira_password@localhost:5432/mira_db

# Settings
PERMISSION_LEVEL=ADVANCED
USE_TTS=False
```

---

## 📊 Database Queries

### View Recent Conversations:
```sql
SELECT role, content, timestamp 
FROM conversations 
WHERE session_id = 'default' 
ORDER BY timestamp DESC 
LIMIT 10;
```

### View Action Stats:
```sql
SELECT 
    action_type, 
    COUNT(*) as count,
    SUM(CASE WHEN success THEN 1 ELSE 0 END) as successes
FROM actions 
GROUP BY action_type;
```

### View Agent State:
```sql
SELECT * FROM agent_states WHERE session_id = 'default';
```

---

## 🧪 Testing

### Test Database Connection:
```python
from memory import db_manager, MemoryManager

# Test connection
with db_manager.get_session() as session:
    print("✅ Database connected!")

# Test memory
memory = MemoryManager(session_id="test")
memory.add_conversation("user", "Hello")
memory.add_conversation("assistant", "Hi there!")

print("Recent:", memory.get_recent_conversations())
```

### Test CLI:
```bash
python main.py

You: Halo
Mira: [Response...]

You: Buat file test.txt
Mira: [Creates file...]

You: Lihat layar
Mira: [Takes screenshot & analyzes...]
```

---

## 🔍 Monitoring

### View Database Size:
```sql
SELECT 
    pg_size_pretty(pg_database_size('mira_db')) as size;
```

### View Table Sizes:
```sql
SELECT 
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
```

### Clean Old Data:
```python
from memory import MemoryManager

memory = MemoryManager()
memory.cleanup_old_data(days=30)  # Delete data older than 30 days
```

---

## 🐛 Troubleshooting

### "Database connection failed"
```bash
# Check if Postgres is running
docker ps | grep postgres

# Restart
docker-compose restart postgres

# Check logs
docker-compose logs postgres
```

### "Port 5432 already in use"
```bash
# Stop other Postgres instances
sudo systemctl stop postgresql

# Or change port in docker-compose.yml
ports:
  - "5433:5432"  # Use 5433 instead
```

### "Table does not exist"
```bash
# Run migrations/create tables
python -c "from memory import init_database; init_database()"
```

---

## 📈 Performance Tips

### 1. **Database Indexing**
```sql
-- Already indexed in models.py:
- session_id (for faster queries)
- timestamp (for recent data)
- key (for memory lookup)
```

### 2. **Connection Pooling**
```python
# Already configured in database.py:
pool_size=10
max_overflow=20
```

### 3. **Memory Cleanup**
```python
# Run periodically:
memory.cleanup_old_data(days=30)
```

---

## 🔒 Security

### 1. **API Keys**
```bash
# Never commit .env to git!
# Already in .gitignore
```

### 2. **Database**
```bash
# Change default password in docker-compose.yml
POSTGRES_PASSWORD: your-secure-password

# Update DATABASE_URL in .env
```

### 3. **Network**
```bash
# Postgres only accessible on localhost
# pgAdmin also localhost only
```

---

## 📚 Code Examples

### Add Custom Skill:
```python
# skills/my_skill.py
def my_custom_skill(param: str) -> dict:
    """My custom skill"""
    try:
        # Your code here
        return {
            "success": True,
            "message": f"Executed with {param}"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }
```

### Query Memory:
```python
from memory import MemoryManager

memory = MemoryManager(session_id="user123")

# Store memory
memory.store_memory("user_name", "John", "preference", importance=8)

# Recall memory
name = memory.recall_memory("user_name")
print(f"User: {name}")

# Search memories
results = memory.search_memories("John")
```

---

## 🎉 What's Different from Old Code?

| Old | New |
|-----|-----|
| ❌ Single file (874 lines) | ✅ Modular structure |
| ❌ In-memory lists | ✅ PostgreSQL database |
| ❌ No persistence | ✅ Full persistence |
| ❌ Hardcoded config | ✅ .env configuration |
| ❌ No docker | ✅ Docker-compose |
| ❌ Manual setup | ✅ Auto migrations |

---

## ✅ Checklist

**Setup:**
- [ ] Project structure created
- [ ] .env configured with API keys
- [ ] Docker Postgres running
- [ ] Dependencies installed
- [ ] Database initialized

**Testing:**
- [ ] `python main.py` runs
- [ ] Can send messages
- [ ] Actions execute
- [ ] Database stores data
- [ ] pgAdmin accessible

**Optional:**
- [ ] TTS model downloaded
- [ ] Custom skills added
- [ ] Production database configured

---

## 🚀 Next Steps

1. **Deploy to Production**
   - Use managed PostgreSQL (AWS RDS, etc)
   - Add Redis for caching
   - Load balancer for scale

2. **Add Features**
   - WebSocket for real-time
   - FastAPI endpoints
   - Web UI

3. **Monitoring**
   - Add logging (loguru)
   - Metrics (Prometheus)
   - Alerting

---

**Professional autonomous agent with persistent memory!** 🤖✨

All conversations and actions now stored in PostgreSQL!
