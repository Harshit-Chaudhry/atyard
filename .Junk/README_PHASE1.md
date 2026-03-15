# 🎯 ATYard - Phase 1: Infrastructure Setup

**Status:** ✅ Ready to Run  
**Phase:** Foundation (Weeks 1-2)  
**Last Updated:** January 31, 2026

---

## 📋 What's Included in Phase 1

Phase 1 establishes the complete infrastructure foundation for ATYard:

- ✅ **Docker Infrastructure** - Kafka, Zookeeper, PostgreSQL, Redis, PgAdmin
- ✅ **Database Schema** - All 12 tables with indexes, triggers, and views
- ✅ **Kafka Topics** - 10 topics with proper configuration
- ✅ **Seed Data** - 20 yard blocks, 15 pieces of equipment
- ✅ **Configuration System** - Centralized settings management
- ✅ **Event Schemas** - Pydantic models for all event types
- ✅ **Base Infrastructure** - Ready for service development

---

## 🚀 Quick Start (5 Minutes)

### Prerequisites

```bash
# Required
- Docker 20.10+
- Docker Compose 2.0+
- Python 3.11+

# Verify installation
docker --version
docker-compose --version
python --version
```

### Step 1: Clone and Setup

```bash
# Navigate to project directory
cd atyard

# Copy environment file
cp docker/.env.example docker/.env

# (Optional) Edit .env file with your settings
nano docker/.env
```

### Step 2: Start Everything

```bash
# Run the startup script
bash scripts/start_all.sh
```

This will:
1. Start all Docker containers (Kafka, PostgreSQL, Redis, etc.)
2. Wait for services to be healthy
3. Create all Kafka topics
4. Display service status

**⏱ Total time: ~2 minutes**

### Step 3: Verify Installation

```bash
# Check all containers are running
docker ps

# You should see:
# - atyard-zookeeper
# - atyard-kafka-1
# - atyard-kafka-2  
# - atyard-kafka-3
# - atyard-kafka-ui
# - atyard-postgres
# - atyard-pgadmin
# - atyard-redis
```

### Step 4: Access Web Interfaces

- **Kafka UI:** http://localhost:8080
- **PgAdmin:** http://localhost:5050
  - Email: `admin@atyard.com`
  - Password: `admin`

---

## 📁 Project Structure

```
atyard/
├── docker/
│   ├── docker-compose.yml          ← All infrastructure services
│   ├── .env.example                ← Environment variables template
│   └── .env                        ← Your local config (create from .env.example)
│
├── database/
│   └── migrations/
│       ├── 001_create_tables.sql   ← Complete database schema
│       ├── 002_seed_blocks.sql     ← 20 yard blocks
│       └── 003_seed_equipment.sql  ← 15 equipment units
│
├── config/
│   ├── __init__.py
│   ├── settings.py                 ← Centralized configuration
│   ├── database.py                 ← SQLAlchemy setup
│   └── kafka_config.py             ← Kafka producer/consumer config
│
├── shared/
│   └── events.py                   ← Event schema definitions
│
├── scripts/
│   ├── start_all.sh                ← Start everything
│   ├── stop_all.sh                 ← Stop everything
│   └── create_topics.sh            ← Create Kafka topics
│
└── requirements.txt                ← Python dependencies
```

---

## 🗄️ Database Schema

### Tables Created (12 total)

1. **containers** - All containers in the yard
2. **yard_blocks** - Physical storage areas (20 blocks)
3. **equipment** - Container handling equipment (15 units)
4. **tasks** - Container movement work orders
5. **events** - Complete audit trail
6. **ml_predictions** - ML predictions and accuracy
7. **rules_violations** - Business rules violations
8. **feedback_loop** - ML training data
9. **yard_snapshots** - Periodic state captures
10. **decisions** - Automated decision audit trail
11. **operators** - Yard operators
12. **model_versions** - ML model versioning

### Seed Data Summary

**Yard Blocks (20):**
- Import: 4 blocks (400 slots)
- Export: 4 blocks (520 slots)
- Reefer: 3 blocks (170 slots with power)
- Hazmat: 2 blocks (80 slots, segregated)
- Empty: 2 blocks (400 slots)
- Storage: 2 blocks (300 slots)
- Tranship: 2 blocks (200 slots)
- **Total: 2,070 container slots**

**Equipment (15 units):**
- RTG Cranes: 5 units (45,000 kg capacity)
- Reach Stackers: 4 units (45,000 kg capacity)
- Empty Handlers: 3 units (11,000 kg capacity)
- Yard Trucks: 3 units (for horizontal transport)

---

## 📡 Kafka Topics

### Topics Created (10)

| Topic | Partitions | Retention | Purpose |
|-------|-----------|-----------|---------|
| container-events | 3 | 7 days | Container arrival, movement |
| equipment-events | 3 | 7 days | Equipment status, GPS |
| task-events | 5 | 30 days | Task lifecycle |
| decision-events | 2 | 30 days | Decision making |
| ml-events | 2 | 90 days | ML predictions |
| feedback-events | 2 | 180 days | Learning data |
| exception-events | 1 | 90 days | Errors, anomalies |
| twin-state-events | 2 | 7 days | Digital twin updates |
| rules-events | 2 | 30 days | Rules validation |
| dlq-events | 1 | 180 days | Dead letter queue |

All topics have:
- Replication factor: 2
- Min in-sync replicas: 2

---

## 🔧 Configuration

### Environment Variables

All configuration is managed via `.env` file in the `docker/` directory.

**Key Settings:**

```bash
# Database
POSTGRES_DB=atyard
POSTGRES_USER=atyard_user
POSTGRES_PASSWORD=atyard_secure_pass_2026

# Kafka
KAFKA_BOOTSTRAP_SERVERS=localhost:19092,localhost:19093,localhost:19094

# Redis
REDIS_PASSWORD=redis_pass_2026

# ML Settings
ML_RETRAIN_THRESHOLD_SAMPLES=1000
ML_RETRAIN_THRESHOLD_ACCURACY=0.80

# Decision Engine Weights
DECISION_STORAGE_DISTANCE_WEIGHT=0.40
DECISION_STORAGE_UTILIZATION_WEIGHT=0.30
```

See `docker/.env.example` for all available settings.

---

## 🧪 Testing the Setup

### Test 1: Database Connection

```bash
# Connect to PostgreSQL
docker exec -it atyard-postgres psql -U atyard_user -d atyard

# Run a test query
SELECT COUNT(*) FROM yard_blocks;
-- Should return: 20

SELECT COUNT(*) FROM equipment;
-- Should return: 15

# Exit
\q
```

### Test 2: Kafka Topics

```bash
# List all topics
docker exec atyard-kafka-1 kafka-topics --list --bootstrap-server kafka-1:9092

# Should show all 10 topics
```

### Test 3: Redis

```bash
# Test Redis connection
docker exec -it atyard-redis redis-cli -a redis_pass_2026

# Test command
PING
# Should return: PONG

# Exit
exit
```

### Test 4: Web Interfaces

**Kafka UI (http://localhost:8080):**
- Should see "atyard-cluster"
- Click "Topics" - should list all 10 topics
- Topics should show 0 messages (no data yet)

**PgAdmin (http://localhost:5050):**
1. Login with `admin@atyard.com` / `admin`
2. Add server:
   - Name: ATYard
   - Host: postgres
   - Port: 5432
   - Database: atyard
   - Username: atyard_user
   - Password: atyard_secure_pass_2026
3. Browse tables under Schemas → public → Tables

---

## 🐍 Python Setup

### Install Dependencies

```bash
# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Test Configuration

```python
# Test settings loading
python -c "from config import settings; print(settings.database_url)"
# Should print: postgresql://atyard_user:...

# Test database connection
python -c "from config.database import check_db_connection; print(check_db_connection())"
# Should print: True
```

---

## 🛠️ Common Operations

### View Container Logs

```bash
# View all logs
docker-compose -f docker/docker-compose.yml logs

# View specific service
docker-compose -f docker/docker-compose.yml logs kafka-1
docker-compose -f docker/docker-compose.yml logs postgres

# Follow logs in real-time
docker-compose -f docker/docker-compose.yml logs -f
```

### Restart a Service

```bash
cd docker
docker-compose restart kafka-1
docker-compose restart postgres
```

### Access Container Shell

```bash
# PostgreSQL
docker exec -it atyard-postgres bash

# Kafka
docker exec -it atyard-kafka-1 bash

# Redis
docker exec -it atyard-redis sh
```

### Stop All Services

```bash
bash scripts/stop_all.sh
```

### Remove All Data (CAUTION)

```bash
cd docker
docker-compose down -v
```

This will delete all database data, Kafka messages, etc.

---

## 📊 Resource Usage

### Expected Resource Requirements

- **CPU:** ~2-4 cores
- **RAM:** ~4-6 GB
- **Disk:** ~10 GB (for data volumes)

### Monitor Resources

```bash
# Docker stats
docker stats

# Specific container
docker stats atyard-postgres
```

---

## 🐛 Troubleshooting

### Issue: Services won't start

**Solution:**
```bash
# Check if ports are already in use
netstat -tuln | grep -E '5432|6379|2181|9092|8080'

# Stop conflicting services or change ports in docker-compose.yml
```

### Issue: Kafka topics not created

**Solution:**
```bash
# Manually create topics
bash scripts/create_topics.sh

# Verify
docker exec atyard-kafka-1 kafka-topics --list --bootstrap-server kafka-1:9092
```

### Issue: PostgreSQL connection refused

**Solution:**
```bash
# Check PostgreSQL is healthy
docker exec atyard-postgres pg_isready -U atyard_user

# View logs
docker logs atyard-postgres

# Restart if needed
docker-compose -f docker/docker-compose.yml restart postgres
```

### Issue: Kafka UI shows no brokers

**Solution:**
```bash
# Wait 30 seconds after startup for Kafka to initialize
# Then refresh Kafka UI in browser

# Check Kafka broker logs
docker logs atyard-kafka-1
```

---

## ✅ Phase 1 Completion Checklist

- [ ] All Docker containers running (`docker ps` shows 8 containers)
- [ ] Can access Kafka UI at http://localhost:8080
- [ ] Can access PgAdmin at http://localhost:5050
- [ ] Database has 20 blocks (`SELECT COUNT(*) FROM yard_blocks;`)
- [ ] Database has 15 equipment (`SELECT COUNT(*) FROM equipment;`)
- [ ] All 10 Kafka topics created
- [ ] Python dependencies installed
- [ ] Configuration module loads without errors

---

## 🎯 Next Steps (Phase 2)

Once Phase 1 is verified, you're ready for Phase 2: Event Ingestion

**Phase 2 will add:**
- FastAPI ingestion endpoints
- Kafka producers for gate/equipment events
- Event validation and publishing
- Simple event simulator

**To proceed to Phase 2:**
```bash
# Just say: "START PHASE 2" or "BUILD EVENT INGESTION SERVICE"
```

---

## 📞 Support

### Useful Commands Reference

```bash
# Start everything
bash scripts/start_all.sh

# Stop everything
bash scripts/stop_all.sh

# View logs
docker-compose -f docker/docker-compose.yml logs -f

# Database shell
docker exec -it atyard-postgres psql -U atyard_user -d atyard

# Kafka topics
docker exec atyard-kafka-1 kafka-topics --list --bootstrap-server kafka-1:9092

# Redis CLI
docker exec -it atyard-redis redis-cli -a redis_pass_2026

# Check service health
docker-compose -f docker/docker-compose.yml ps
```

---

**Phase 1 Complete! 🎉**

You now have a production-ready infrastructure foundation for ATYard.
