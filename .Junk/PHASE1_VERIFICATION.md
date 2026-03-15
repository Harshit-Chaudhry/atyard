# ✅ Phase 1 - Verification Checklist

**Date:** January 31, 2026  
**Phase:** Infrastructure Setup (Weeks 1-2)  
**Status:** Ready for Verification

---

## 📋 Pre-Start Checklist

Before running `start_all.sh`, verify:

- [ ] Docker is installed and running
- [ ] Docker Compose is installed (v2.0+)
- [ ] Python 3.11+ is installed
- [ ] Ports are available:
  - 5432 (PostgreSQL)
  - 6379 (Redis)
  - 2181 (Zookeeper)
  - 9092, 9093, 9094 (Kafka brokers)
  - 19092, 19093, 19094 (Kafka external)
  - 8080 (Kafka UI)
  - 5050 (PgAdmin)

**Check ports:**
```bash
# Linux/Mac
netstat -tuln | grep -E '5432|6379|2181|9092|8080|5050'

# Should return nothing (ports available)
```

---

## 🚀 Installation Steps

### Step 1: Environment Setup

```bash
# Navigate to project
cd atyard

# Copy environment file
cp docker/.env.example docker/.env

# ✓ Verify .env file exists
ls -la docker/.env
```

**Expected:** `.env` file created in `docker/` directory

---

### Step 2: Start Infrastructure

```bash
# Run startup script
bash scripts/start_all.sh
```

**Expected Output:**
```
==================================================
ATYard - Starting All Services
==================================================

Step 1: Starting Docker Infrastructure...
✓ Docker services started

Step 2: Waiting for services to be ready...
  → Waiting for PostgreSQL...
  ✓ PostgreSQL ready
  → Waiting for Kafka...
  ✓ Kafka ready
  → Waiting for Redis...
  ✓ Redis ready

Step 3: Creating Kafka Topics...
[Topic creation logs...]

Step 4: Service Status
[Container status table...]

==================================================
✓ All services started successfully!
==================================================
```

---

## 🔍 Verification Tests

### Test 1: Docker Containers Running

```bash
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
```

**Expected:** 8 containers running:
```
NAMES                   STATUS              PORTS
atyard-kafka-ui        Up X minutes        0.0.0.0:8080->8080/tcp
atyard-pgadmin         Up X minutes        0.0.0.0:5050->80/tcp
atyard-redis           Up X minutes        0.0.0.0:6379->6379/tcp
atyard-postgres        Up X minutes        0.0.0.0:5432->5432/tcp
atyard-kafka-3         Up X minutes        0.0.0.0:9094->9094/tcp, ...
atyard-kafka-2         Up X minutes        0.0.0.0:9093->9093/tcp, ...
atyard-kafka-1         Up X minutes        0.0.0.0:9092->9092/tcp, ...
atyard-zookeeper       Up X minutes        0.0.0.0:2181->2181/tcp
```

**Checklist:**
- [ ] All 8 containers show "Up" status
- [ ] No containers in "Restarting" state
- [ ] All expected ports are mapped

---

### Test 2: PostgreSQL Database

```bash
# Connect to PostgreSQL
docker exec -it atyard-postgres psql -U atyard_user -d atyard
```

**Inside PostgreSQL, run:**
```sql
-- Check tables exist
\dt

-- Should show 12 tables:
-- containers, yard_blocks, equipment, tasks, events,
-- ml_predictions, rules_violations, feedback_loop,
-- yard_snapshots, decisions, operators, model_versions
```

**Count records:**
```sql
-- Check yard blocks
SELECT COUNT(*) as total_blocks FROM yard_blocks;
-- Expected: 20

-- Check equipment
SELECT COUNT(*) as total_equipment FROM equipment;
-- Expected: 15

-- Check blocks by zone
SELECT zone, COUNT(*) as count, SUM(total_slots) as capacity
FROM yard_blocks
GROUP BY zone
ORDER BY zone;

-- Expected:
-- EMPTY     | 2  | 400
-- EXPORT    | 4  | 520
-- HAZMAT    | 2  | 80
-- IMPORT    | 4  | 400
-- REEFER    | 3  | 170
-- STORAGE   | 2  | 300
-- TRANSHIP  | 2  | 200

-- Exit
\q
```

**Checklist:**
- [ ] Can connect to PostgreSQL
- [ ] 12 tables exist
- [ ] 20 yard blocks seeded
- [ ] 15 equipment units seeded
- [ ] Zone distribution correct

---

### Test 3: Kafka Topics

```bash
# List all topics
docker exec atyard-kafka-1 kafka-topics --list --bootstrap-server kafka-1:9092
```

**Expected:** 10 topics
```
container-events
decision-events
dlq-events
equipment-events
exception-events
feedback-events
ml-events
rules-events
task-events
twin-state-events
```

**Check topic details:**
```bash
docker exec atyard-kafka-1 kafka-topics \
  --describe \
  --topic container-events \
  --bootstrap-server kafka-1:9092
```

**Expected for each topic:**
- Partitions: 2-5 (varies by topic)
- Replication Factor: 2
- Min In-Sync Replicas: 2

**Checklist:**
- [ ] All 10 topics exist
- [ ] Correct partition counts
- [ ] Replication factor = 2

---

### Test 4: Redis

```bash
# Test Redis connection
docker exec -it atyard-redis redis-cli -a redis_pass_2026 ping
```

**Expected:** `PONG`

```bash
# Set and get a test value
docker exec -it atyard-redis redis-cli -a redis_pass_2026 <<EOF
SET test_key "Hello ATYard"
GET test_key
DEL test_key
EOF
```

**Expected:**
```
OK
"Hello ATYard"
(integer) 1
```

**Checklist:**
- [ ] Redis responds to PING
- [ ] Can SET/GET values
- [ ] Authentication works

---

### Test 5: Web Interfaces

#### Kafka UI (http://localhost:8080)

**Steps:**
1. Open browser to http://localhost:8080
2. Click on "atyard-cluster"
3. Navigate to "Topics"

**Verify:**
- [ ] Can access Kafka UI
- [ ] "atyard-cluster" is visible
- [ ] All 10 topics are listed
- [ ] Can view topic details
- [ ] Message count shows 0 (no messages yet)

#### PgAdmin (http://localhost:5050)

**Steps:**
1. Open browser to http://localhost:5050
2. Login:
   - Email: `admin@atyard.com`
   - Password: `admin`
3. Add new server:
   - **General Tab:**
     - Name: `ATYard`
   - **Connection Tab:**
     - Host: `postgres`
     - Port: `5432`
     - Database: `atyard`
     - Username: `atyard_user`
     - Password: `atyard_secure_pass_2026`
4. Save
5. Navigate: Servers → ATYard → Databases → atyard → Schemas → public → Tables

**Verify:**
- [ ] Can login to PgAdmin
- [ ] Can connect to PostgreSQL
- [ ] Can see all 12 tables
- [ ] Can run queries in Query Tool

---

### Test 6: Python Configuration

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

**Test configuration loading:**
```bash
# Test settings
python -c "from config import settings; print('Database URL:', settings.database_url)"

# Test database connection
python -c "from config.database import check_db_connection; print('DB Connected:', check_db_connection())"

# Test Kafka config
python -c "from config.kafka_config import TOPICS; print('Topics:', list(TOPICS.keys()))"

# Test event schemas
python -c "from shared.events import BaseEvent, GateContainerArrivedEvent; print('Events loaded successfully')"
```

**Expected:** All commands execute without errors

**Checklist:**
- [ ] Virtual environment created
- [ ] All dependencies installed
- [ ] Settings module loads
- [ ] Database connection successful
- [ ] Kafka config accessible
- [ ] Event schemas import successfully

---

## 📊 Health Check Summary

Run this comprehensive health check:

```bash
#!/bin/bash

echo "=== ATYard Phase 1 Health Check ==="
echo ""

# 1. Docker containers
echo "1. Docker Containers:"
RUNNING=$(docker ps --filter "name=atyard-" --format "{{.Names}}" | wc -l)
echo "   Running: $RUNNING/8"
echo ""

# 2. PostgreSQL
echo "2. PostgreSQL:"
docker exec atyard-postgres psql -U atyard_user -d atyard -c "SELECT COUNT(*) FROM yard_blocks;" -t | xargs echo "   Blocks:"
docker exec atyard-postgres psql -U atyard_user -d atyard -c "SELECT COUNT(*) FROM equipment;" -t | xargs echo "   Equipment:"
echo ""

# 3. Kafka
echo "3. Kafka Topics:"
TOPICS=$(docker exec atyard-kafka-1 kafka-topics --list --bootstrap-server kafka-1:9092 2>/dev/null | wc -l)
echo "   Topics: $TOPICS/10"
echo ""

# 4. Redis
echo "4. Redis:"
docker exec atyard-redis redis-cli -a redis_pass_2026 ping 2>/dev/null | xargs echo "   Status:"
echo ""

echo "=== Health Check Complete ==="
```

**Expected Output:**
```
=== ATYard Phase 1 Health Check ===

1. Docker Containers:
   Running: 8/8

2. PostgreSQL:
   Blocks: 20
   Equipment: 15

3. Kafka Topics:
   Topics: 10/10

4. Redis:
   Status: PONG

=== Health Check Complete ===
```

---

## 🐛 Troubleshooting

### Issue: Port Already in Use

**Symptom:**
```
Error: bind: address already in use
```

**Solution:**
```bash
# Find process using port (example: 5432)
lsof -i :5432

# Kill process
kill -9 <PID>

# Or change port in docker-compose.yml
```

---

### Issue: Kafka Topics Not Created

**Symptom:** `kafka-topics --list` shows fewer than 10 topics

**Solution:**
```bash
# Wait 30 seconds for Kafka to initialize
sleep 30

# Manually run topic creation
bash scripts/create_topics.sh
```

---

### Issue: PostgreSQL Won't Start

**Symptom:** `atyard-postgres` container keeps restarting

**Solution:**
```bash
# Check logs
docker logs atyard-postgres

# Common fix: Remove old volume
docker-compose -f docker/docker-compose.yml down -v
docker-compose -f docker/docker-compose.yml up -d
```

---

### Issue: Python Import Errors

**Symptom:** `ModuleNotFoundError` when importing config or shared

**Solution:**
```bash
# Ensure you're in project root
pwd  # Should show .../atyard

# Add to PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# Or install in development mode
pip install -e .
```

---

## ✅ Final Checklist

Mark each item as you verify:

**Infrastructure:**
- [ ] Docker Compose running 8 containers
- [ ] All containers healthy (no restarts)
- [ ] Can access Kafka UI (http://localhost:8080)
- [ ] Can access PgAdmin (http://localhost:5050)

**Database:**
- [ ] PostgreSQL accessible
- [ ] 12 tables created
- [ ] 20 blocks seeded
- [ ] 15 equipment seeded
- [ ] Triggers and views created

**Kafka:**
- [ ] 10 topics created
- [ ] Correct partitions/replication
- [ ] No errors in Kafka logs

**Redis:**
- [ ] Responds to PING
- [ ] Can SET/GET values

**Python:**
- [ ] Dependencies installed
- [ ] Config module works
- [ ] Database connection successful
- [ ] Event schemas importable

**Documentation:**
- [ ] README.md reviewed
- [ ] README_PHASE1.md read
- [ ] Environment variables understood

---

## 🎯 Phase 1 Complete!

If all items are checked, **Phase 1 is successfully complete!**

You now have:
- ✅ Production-ready infrastructure
- ✅ Complete database schema
- ✅ Kafka event bus configured
- ✅ Seed data loaded
- ✅ Configuration system ready
- ✅ Foundation for all services

---

## 🚀 Next Steps

**Ready for Phase 2?**

Phase 2 will build the **Event Ingestion Service**:
- FastAPI endpoints for receiving events
- Kafka producers
- Event validation
- Data normalization

**To start Phase 2:**
```bash
# Just say: "START PHASE 2" or "BUILD EVENT INGESTION SERVICE"
```

---

**Congratulations on completing Phase 1! 🎉**
