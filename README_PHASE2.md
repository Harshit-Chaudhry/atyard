# 🚀 Phase 2: Event Ingestion Service - Complete Guide

**Status:** ✅ Ready to Use  
**Phase:** Event Ingestion (Weeks 3-4)  
**Prerequisites:** Phase 1 Infrastructure Running

---

## 📋 What's New in Phase 2

Phase 2 adds the **Event Ingestion Service** - the entry point for all external data:

- ✅ **FastAPI REST Endpoints** - Receive container and equipment events
- ✅ **Kafka Producers** - Publish events to Kafka topics
- ✅ **Data Validation** - Pydantic models ensure data quality
- ✅ **Event Normalization** - Standardize data from different sources
- ✅ **Container Simulator** - Generate realistic test data

---

## 🏗️ Architecture

```
External Systems          Event Ingestion API        Kafka Topics
─────────────────         ──────────────────         ────────────

Gate System     ──────►   POST /gate/container   ──►  container-events
                          POST /gate/truck-entry
                          POST /gate/truck-exit

Equipment GPS   ──────►   POST /equipment/gps    ──►  equipment-events
System                    POST /equipment/status

TOS System      ──────►   POST /vessel/arrival   ──►  container-events
                          POST /booking
```

---

## 📁 New Files Added

```
services/
├── event-ingestion/
│   ├── __init__.py
│   ├── producers/
│   │   ├── __init__.py
│   │   ├── gate_producer.py         ← Container arrivals
│   │   └── equipment_producer.py    ← GPS updates, status changes
│   └── api/
│       ├── __init__.py
│       └── ingestion_api.py         ← FastAPI endpoints

shared/
├── base_producer.py                 ← Reusable Kafka producer
└── base_consumer.py                 ← Reusable Kafka consumer

simulators/
├── __init__.py
└── container_simulator.py           ← Test data generator
```

---

## 🚀 Quick Start

### Step 1: Ensure Infrastructure is Running

```bash
cd ~/Desktop/work/atyard/docker
docker ps

# Should see 8 containers running
# If not, start them:
docker compose up -d
```

### Step 2: Install Python Dependencies (if not done)

```bash
cd ~/Desktop/work/atyard

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Start the Event Ingestion API

```bash
# Make sure you're in the project root
cd ~/Desktop/work/atyard

# Add project to PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# Start the API
python services/event-ingestion/api/ingestion_api.py
```

**Expected output:**
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Kafka producer initialized successfully
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

---

## 🌐 API Endpoints

### Base URL
```
http://localhost:8000
```

### Health Check
```bash
curl http://localhost:8000/health
```

### OpenAPI Documentation
Open in browser: **http://localhost:8000/docs**

---

## 📡 Available Endpoints

### 1. Container Arrival

**POST** `/api/v1/events/gate/container-arrival`

```bash
curl -X POST http://localhost:8000/api/v1/events/gate/container-arrival \
  -H "Content-Type: application/json" \
  -d '{
    "container_id": "MAEU123456",
    "size": "40FT",
    "type": "DRY",
    "weight_kg": 25000,
    "priority": 2,
    "destination_type": "IMPORT",
    "cargo_type": "ELECTRONICS",
    "truck_id": "TRK001",
    "booking_number": "BK123456"
  }'
```

**Response:**
```json
{
  "success": true,
  "message": "Container arrival event published successfully",
  "event_id": "MAEU123456",
  "timestamp": "2026-02-04T12:00:00.000Z"
}
```

---

### 2. Equipment GPS Update

**POST** `/api/v1/events/equipment/gps-update`

```bash
curl -X POST http://localhost:8000/api/v1/events/equipment/gps-update \
  -H "Content-Type: application/json" \
  -d '{
    "equipment_id": "RTG_01",
    "latitude": 21.1458,
    "longitude": 79.0882,
    "speed_kmh": 5.5,
    "current_location": "BLOCK_A1",
    "battery_level": 85
  }'
```

---

### 3. Equipment Status Change

**POST** `/api/v1/events/equipment/status-change`

```bash
curl -X POST http://localhost:8000/api/v1/events/equipment/status-change \
  -H "Content-Type: application/json" \
  -d '{
    "equipment_id": "RTG_01",
    "old_status": "IDLE",
    "new_status": "BUSY",
    "reason": "Assigned to task",
    "current_task_id": 12345,
    "operator_id": "OP001"
  }'
```

---

### 4. Truck Entry

**POST** `/api/v1/events/gate/truck-entry`

```bash
curl -X POST http://localhost:8000/api/v1/events/gate/truck-entry \
  -H "Content-Type: application/json" \
  -d '{
    "truck_id": "TRK001",
    "driver_name": "John Doe",
    "license_plate": "MH12AB1234",
    "containers": ["MAEU123456", "MSCU789012"]
  }'
```

---

### 5. Truck Exit

**POST** `/api/v1/events/gate/truck-exit`

```bash
curl -X POST http://localhost:8000/api/v1/events/gate/truck-exit \
  -H "Content-Type: application/json" \
  -d '{
    "truck_id": "TRK001",
    "containers": ["MAEU123456"]
  }'
```

---

## 🎮 Using the Container Simulator

### Quick Test (5 containers)

```bash
cd ~/Desktop/work/atyard
python simulators/container_simulator.py test
```

**Output:**
```
==========================================================
ATYard Container Arrival Simulator
==========================================================
Generating 5 containers...
Delay: 1.0s
API: http://localhost:8000/api/v1/events/gate/container-arrival
==========================================================

[1/5] ✓ Container MAEU456789 - 40FT DRY - 28000kg - Priority 2
[2/5] ✓ Container MSCU123456 - 20FT REEFER - 18000kg - Priority 1
[3/5] ✓ Container CMDU789012 - 40FT HAZMAT - 25000kg - Priority 2
...
```

### Burst Mode (20 containers instantly)

```bash
python simulators/container_simulator.py burst
```

### Realistic Traffic (5 minutes)

```bash
python simulators/container_simulator.py realistic
```

This simulates varying arrival rates (1-5 containers per minute).

### Load Test (100 containers)

```bash
python simulators/container_simulator.py load
```

Sends 100 containers with 0.5 second delay.

---

## ✅ Verify Events in Kafka

### Method 1: Kafka UI (Recommended)

1. Open http://localhost:8080
2. Click "atyard-cluster"
3. Click "Topics"
4. Click "container-events"
5. Click "Messages"
6. You should see all published events!

### Method 2: Command Line

```bash
# Consume messages from container-events topic
docker exec -it atyard-kafka-1 kafka-console-consumer \
  --bootstrap-server kafka-1:9092 \
  --topic container-events \
  --from-beginning \
  --max-messages 10
```

You should see JSON events flowing through!

---

## 🧪 Testing Workflow

### Complete Test Sequence

```bash
# Terminal 1: Start infrastructure (if not running)
cd ~/Desktop/work/atyard/docker
docker compose up -d

# Terminal 2: Start Event Ingestion API
cd ~/Desktop/work/atyard
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
source venv/bin/activate
python services/event-ingestion/api/ingestion_api.py

# Terminal 3: Run simulator
cd ~/Desktop/work/atyard
python simulators/container_simulator.py test

# Terminal 4: Watch Kafka (optional)
docker exec -it atyard-kafka-1 kafka-console-consumer \
  --bootstrap-server kafka-1:9092 \
  --topic container-events \
  --from-beginning
```

---

## 📊 Monitoring

### Check API Logs

The API logs show all incoming requests and published events:

```
INFO:     127.0.0.1:54321 - "POST /api/v1/events/gate/container-arrival HTTP/1.1" 201 Created
INFO:     Received container arrival: MAEU123456
INFO:     Container arrival event published: container_id=MAEU123456, event_id=abc-123
INFO:     Event published successfully: topic=container-events, partition=1, offset=42
```

### Check Kafka Metrics

Open Kafka UI (http://localhost:8080) to see:
- Messages per second
- Topic size
- Consumer lag
- Partition distribution

---

## 🔍 Debugging

### Issue: API won't start

**Error:** `ModuleNotFoundError: No module named 'config'`

**Solution:**
```bash
# Set PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# Or run from project root
cd ~/Desktop/work/atyard
python services/event-ingestion/api/ingestion_api.py
```

---

### Issue: Can't connect to Kafka

**Error:** `NoBrokersAvailable`

**Solution:**
```bash
# Check Kafka is running
docker ps | grep kafka

# Check Kafka logs
docker logs atyard-kafka-1

# Restart Kafka if needed
cd docker
docker compose restart kafka-1 kafka-2 kafka-3
```

---

### Issue: Events not appearing in Kafka

**Check:**
1. API returns success (`"success": true`)
2. Check API logs for "Event published successfully"
3. Check Kafka UI for message count increasing
4. Use kafka-console-consumer to read messages

---

## 📈 Performance Metrics

### Expected Performance

| Metric | Target | Measured |
|--------|--------|----------|
| API Latency (p95) | <200ms | TBD |
| Event Publish Time | <100ms | TBD |
| Throughput | 100+ events/sec | TBD |

### Measure Performance

```bash
# Use Apache Bench for load testing
ab -n 1000 -c 10 -p payload.json -T application/json \
  http://localhost:8000/api/v1/events/gate/container-arrival
```

Where `payload.json` contains a sample container arrival.

---

## 🔐 Security Considerations

### Current State (Development)
- No authentication
- No rate limiting
- CORS allows all origins

### Production TODO
- Add JWT authentication
- Implement rate limiting
- Configure CORS properly
- Add API key validation
- Enable HTTPS/TLS

---

## 📚 API Documentation

### Interactive Docs

**Swagger UI:** http://localhost:8000/docs  
**ReDoc:** http://localhost:8000/redoc

### Request Examples

All request examples are available in the Swagger UI with "Try it out" functionality.

---

## ✅ Phase 2 Completion Checklist

- [ ] Infrastructure running (8 containers)
- [ ] Python virtual environment created
- [ ] Dependencies installed
- [ ] Event Ingestion API starts without errors
- [ ] Can access http://localhost:8000/health
- [ ] Can access http://localhost:8000/docs
- [ ] Container simulator sends events successfully
- [ ] Events visible in Kafka UI (http://localhost:8080)
- [ ] Events consumable via kafka-console-consumer

---

## 🎯 What's Next?

**Phase 3: Digital Twin**
- Real-time yard state in memory
- Container location tracking
- Equipment tracking
- Block occupancy management

**To start Phase 3, say:** "START PHASE 3" or "BUILD DIGITAL TWIN"

---

## 📞 Troubleshooting Commands

```bash
# Check all services
docker ps

# Check API is running
curl http://localhost:8000/health

# Check Kafka topics
docker exec atyard-kafka-1 kafka-topics --list --bootstrap-server kafka-1:9092

# Tail API logs
# (Run API in foreground to see logs)

# Check Kafka messages
docker exec -it atyard-kafka-1 kafka-console-consumer \
  --bootstrap-server kafka-1:9092 \
  --topic container-events \
  --from-beginning \
  --max-messages 5

# Reset Kafka consumer group (if needed)
docker exec atyard-kafka-1 kafka-consumer-groups \
  --bootstrap-server kafka-1:9092 \
  --group test-consumer \
  --reset-offsets \
  --to-earliest \
  --execute \
  --topic container-events
```

---

**Phase 2 Complete! 🎉**

You now have a fully functional Event Ingestion API that:
- Receives external events via REST
- Validates and normalizes data
- Publishes to Kafka for downstream processing
- Provides real-time data pipeline foundation
