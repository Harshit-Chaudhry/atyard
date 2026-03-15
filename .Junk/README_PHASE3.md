# 🧠 Phase 3: Digital Twin - Complete Guide

**Status:** ✅ Ready  
**Port:** 8001  
**Prerequisites:** Phase 1 (infra) + Phase 2 (ingestion API) running

---

## 🤔 What is a Digital Twin?

A **Digital Twin** is an exact real-time mirror of your physical yard — held
entirely **in memory** (Python dicts) so every query returns in **< 10ms**.

```
PHYSICAL WORLD               DIGITAL TWIN (memory)
──────────────               ─────────────────────
RTG_01 moves  ──Kafka──────► equip["RTG_01"].location = "BLOCK_B2"
Container arrives ──────────► containers["MAEU123"] = ContainerState(...)
Block fills up  ────────────► blocks["BLOCK_A1"].occupancy = 95

YOUR QUESTION                ANSWER  (< 10ms!)
─────────────                ──────────────────
"Where is MAEU123?"   ──────► containers["MAEU123"].current_location
"Any idle RTGs?"      ──────► [e for e in equip if e.status=="IDLE"]
"Space in BLOCK_A1?"  ──────► blocks["BLOCK_A1"].available_slots
```

---

## 📁 New Files in Phase 3

```
services/digital_twin/
├── __init__.py
├── twin_state.py      ← In-memory data model (ContainerState, BlockState, EquipmentState)
├── state_loader.py    ← Loads PostgreSQL → memory on startup
├── twin_consumer.py   ← Kafka consumer that keeps memory in sync
└── twin_api.py        ← FastAPI query endpoints (port 8001)

scripts/
└── start_digital_twin.sh
```

---

## 🚀 Quick Start

```bash
# Terminal 1: Infrastructure (already running)
# Terminal 2: Event Ingestion API (already running on 8000)

# Terminal 3: Start Digital Twin
cd ~/Desktop/work/atyard
bash scripts/start_digital_twin.sh
```

**Watch the startup logs:**
```
INFO: Loading yard state from database...
INFO: Loaded 20 blocks
INFO: Loaded 15 equipment
INFO: Loaded 0 active containers
INFO: State loaded: 20 blocks, 15 equipment, 0 containers
INFO: TwinEventConsumer started in background thread
INFO: Uvicorn running on http://0.0.0.0:8001
INFO: Digital Twin API ready!
```

✅ The twin loaded all 20 blocks and 15 equipment from your seeded database!

---

## 🌐 API Endpoints

Base URL: **http://localhost:8001**  
Docs: **http://localhost:8001/docs**

### Health
```bash
curl http://localhost:8001/health
```
```json
{
  "status": "healthy",
  "initialized": true,
  "containers": 0,
  "blocks": 20,
  "equipment": 15,
  "last_updated": "2026-02-11T...",
  "events_processed": 0
}
```

---

### Yard Overview (Your Dashboard)
```bash
curl http://localhost:8001/api/v1/yard/status
```
Returns complete summary: utilization, container counts, equipment status.

---

### All Blocks
```bash
# All blocks
curl http://localhost:8001/api/v1/yard/blocks

# Only available blocks
curl "http://localhost:8001/api/v1/yard/blocks?available_only=true"

# Filter by zone
curl "http://localhost:8001/api/v1/yard/blocks?zone=IMPORT"
```

---

### Single Block (with containers inside)
```bash
curl http://localhost:8001/api/v1/blocks/BLOCK_A1
```
```json
{
  "block_id": "BLOCK_A1",
  "zone": "IMPORT",
  "total_slots": 100,
  "occupied": 0,
  "available": 100,
  "utilization_pct": 0.0,
  "containers": []
}
```

---

### Containers
```bash
# Find a specific container
curl http://localhost:8001/api/v1/containers/MAEU123456

# List arrived containers
curl "http://localhost:8001/api/v1/containers?status=ARRIVED"

# List containers in a block
curl "http://localhost:8001/api/v1/containers?location=BLOCK_A1"

# List reefer containers
curl "http://localhost:8001/api/v1/containers?type=REEFER"
```

---

### Equipment
```bash
# All equipment
curl http://localhost:8001/api/v1/equipment

# Idle only
curl "http://localhost:8001/api/v1/equipment?idle_only=true"

# Specific equipment
curl http://localhost:8001/api/v1/equipment/RTG_01

# Available blocks for a reefer
curl "http://localhost:8001/api/v1/blocks/available/list?container_type=REEFER"
```

---

## 🔄 See the Twin Update Live

This is the best part! Watch the twin react in real time:

### Step 1: Open a watch loop (Terminal 4)
```bash
# Watch containers count update every 2 seconds
watch -n 2 'curl -s http://localhost:8001/health | python3 -m json.tool'
```

### Step 2: Send containers (Terminal 5)
```bash
cd ~/Desktop/work/atyard
python simulators/container_simulator.py burst
```

### What you'll see:
```
# BEFORE simulator:
"containers": 0

# AFTER simulator runs:
"containers": 20    ← Twin updated in real time!
```

---

## 🧪 Full Test Walkthrough

### Test 1: Verify initial state loaded
```bash
# Should show 20 blocks and 15 equipment
curl -s http://localhost:8001/health | python3 -m json.tool
```

### Test 2: Check all blocks exist
```bash
curl -s http://localhost:8001/api/v1/yard/blocks | python3 -m json.tool
# Should show all 20 blocks with 0% utilization
```

### Test 3: Check equipment
```bash
curl -s http://localhost:8001/api/v1/equipment | python3 -m json.tool
# Should show all 15 equipment (RTGs, Reach Stackers, etc.)
```

### Test 4: Send containers and watch twin update
```bash
# Terminal A: Watch the twin
curl http://localhost:8001/health

# Terminal B: Send 10 containers
python simulators/container_simulator.py test

# Terminal A again: Containers increased!
curl http://localhost:8001/health
```

### Test 5: Find a specific container
```bash
# Send one specific container
curl -X POST http://localhost:8000/api/v1/events/gate/container-arrival \
  -H "Content-Type: application/json" \
  -d '{"container_id":"FINDME001","size":"40FT","type":"DRY","weight_kg":25000,"priority":1,"destination_type":"IMPORT"}'

# Find it in the twin!
curl http://localhost:8001/api/v1/containers/FINDME001
```

### Test 6: Check available blocks for a reefer
```bash
curl "http://localhost:8001/api/v1/blocks/available/list?container_type=REEFER"
# Should show only REEFER zone blocks (BLOCK_R1, R2, R3)
```

---

## 🔍 All Running Services Now

| Service | Port | Purpose |
|---------|------|---------|
| Kafka UI | 8080 | View Kafka messages |
| PgAdmin | 5050 | View database |
| Ingestion API | 8000 | Receive external events |
| **Digital Twin** | **8001** | **Query live yard state** |

---

## ✅ Phase 3 Checklist

- [ ] Digital twin starts and loads from DB
- [ ] Health shows 20 blocks, 15 equipment
- [ ] `/api/v1/yard/status` returns full summary
- [ ] `/api/v1/yard/blocks` shows all 20 blocks
- [ ] `/api/v1/equipment` shows all 15 equipment
- [ ] Send containers via simulator → count increases in twin
- [ ] Can query a specific container by ID
- [ ] Can find available blocks for REEFER containers
- [ ] Can get idle equipment list

---

## 🎯 What's Next - Phase 4: ML Service

Phase 4 adds **Machine Learning predictions**:

```
Container arrives → ML predicts:
  • "This container will stay for 36 hours"    (dwell time)
  • "Moving it to BLOCK_B2 will take 8 mins"   (move time)

These predictions feed into the Decision Engine (Phase 6)
to choose the OPTIMAL storage location.
```

**Ready?** Say **"START PHASE 4"** 🚀
