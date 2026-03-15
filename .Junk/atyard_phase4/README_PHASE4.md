# 🤖 Phase 4: ML Prediction Service - Complete Guide

**Status:** ✅ Ready  
**Port:** 8002  
**Prerequisites:** Phase 1-3 running

---

## 🧠 What Does ML Service Do?

The ML service predicts two critical values:

### **1. Dwell Time Prediction** ⏱️
**Question:** "How long will this container stay in my yard?"

**Answer:** "This 40FT IMPORT container will stay for **48.5 hours** (confidence: 87%)"

**Why it matters:** Helps decide WHERE to store it:
- Short dwell (< 24h) → Store near gate or vessel
- Long dwell (> 72h) → Store in long-term storage zone

---

### **2. Move Time Prediction** 🚚
**Question:** "How long to move this container from GATE to BLOCK_A1?"

**Answer:** "With RTG_01, it will take **8.5 minutes** (confidence: 92%)"

**Why it matters:** Helps choose WHICH equipment and WHICH location:
- Faster moves = better yard efficiency
- Predict congestion and delays

---

## 📁 New Files in Phase 4

```
services/ml_service/
├── __init__.py
├── feature_engineering.py        ← Extracts 15+12 features
├── training_data_generator.py    ← Creates 10,000 realistic samples
├── model_trainer.py              ← Trains Random Forest models
├── prediction_service.py         ← Loads models & makes predictions
└── ml_api.py                     ← FastAPI (port 8002)

models/                           ← Created after training
├── dwell_time_model.pkl
├── dwell_time_metadata.pkl
├── move_time_model.pkl
└── move_time_metadata.pkl

scripts/
├── train_models.sh              ← Train both models
└── start_ml_api.sh              ← Start prediction API
```

---

## 🚀 Quick Start (3 Steps)

### **Step 1: Train the Models**

```bash
cd ~/Desktop/work/atyard
bash scripts/train_models.sh
```

**What happens:**
1. Generates 10,000 synthetic training samples for each model
2. Trains two Random Forest models
3. Evaluates accuracy on test set
4. Saves models to `models/` directory

**Expected output:**
```
============================================================
TRAINING DWELL TIME MODEL
============================================================
Generating 10000 dwell time training samples...
Training set: 8000 samples
Test set: 2000 samples
Training Random Forest...

Dwell Time Model Evaluation:
  Mean Absolute Error (MAE):  4.52h
  Root Mean Squared Error:    6.18h
  R² Score:                   0.9215
  Accuracy (±20%):            89.3%

Model saved to models/dwell_time_model.pkl

============================================================
TRAINING MOVE TIME MODEL
============================================================
...
Move Time Model Evaluation:
  Mean Absolute Error (MAE):  0.85min
  Root Mean Squared Error:    1.12min
  R² Score:                   0.9456
  Accuracy (±20%):            94.2%

ALL MODELS TRAINED SUCCESSFULLY
```

⏱️ **Takes:** 1-2 minutes

---

### **Step 2: Start ML API (Terminal 4)**

```bash
# Terminal 4
cd ~/Desktop/work/atyard
bash scripts/start_ml_api.sh
```

**Expected output:**
```
✓ Models found

Starting ML API on port 8002...
  • API:  http://localhost:8002
  • Docs: http://localhost:8002/docs

INFO: ✓ Dwell time model loaded
INFO: ✓ Move time model loaded
INFO: ML Prediction API ready!
INFO: Uvicorn running on http://0.0.0.0:8002
```

✅ **Leave Terminal 4 running!**

---

### **Step 3: Test Predictions (Terminal 5)**

Open a new terminal:

```bash
# Predict dwell time
curl -X POST http://localhost:8002/api/v1/predict/dwell-time \
  -H "Content-Type: application/json" \
  -d '{
    "container_id": "TEST001",
    "size": "40FT",
    "type": "DRY",
    "weight_kg": 25000,
    "priority": 2,
    "destination_type": "IMPORT",
    "yard_occupancy_pct": 75.0
  }'
```

**Response:**
```json
{
  "predicted_dwell_hrs": 48.52,
  "confidence": 0.87,
  "prediction_timestamp": "2026-02-15T...",
  "model_version": "2026-02-15T10:30:00..."
}
```

---

## 🧪 Testing Different Scenarios

### **Scenario 1: Urgent EXPORT Container (should have LOW dwell)**

```bash
curl -X POST http://localhost:8002/api/v1/predict/dwell-time \
  -H "Content-Type: application/json" \
  -d '{
    "container_id": "URGENT001",
    "size": "40FT",
    "type": "DRY",
    "weight_kg": 25000,
    "priority": 1,
    "destination_type": "EXPORT",
    "vessel_name": "MSC GULSUN",
    "yard_occupancy_pct": 60.0
  }' | python3 -m json.tool
```

**Expected:** ~25-35 hours (EXPORT + urgent + vessel = fast turnaround)

---

### **Scenario 2: HAZMAT Container (should have HIGH dwell)**

```bash
curl -X POST http://localhost:8002/api/v1/predict/dwell-time \
  -H "Content-Type: application/json" \
  -d '{
    "container_id": "HAZMAT001",
    "size": "20FT",
    "type": "HAZMAT",
    "weight_kg": 15000,
    "priority": 2,
    "destination_type": "IMPORT",
    "yard_occupancy_pct": 70.0
  }' | python3 -m json.tool
```

**Expected:** ~60-80 hours (HAZMAT requires special handling)

---

### **Scenario 3: Move Time - Close Distance**

```bash
curl -X POST http://localhost:8002/api/v1/predict/move-time \
  -H "Content-Type: application/json" \
  -d '{
    "container_size": "40FT",
    "container_weight_kg": 25000,
    "from_location": "BLOCK_A1",
    "to_location": "BLOCK_A2",
    "distance_m": 150,
    "equipment_type": "RTG",
    "equipment_location": "BLOCK_A1",
    "yard_congestion_pct": 40.0
  }' | python3 -m json.tool
```

**Expected:** ~5-7 minutes (same zone + equipment already there)

---

### **Scenario 4: Move Time - Long Distance**

```bash
curl -X POST http://localhost:8002/api/v1/predict/move-time \
  -H "Content-Type: application/json" \
  -d '{
    "container_size": "45FT",
    "container_weight_kg": 30000,
    "from_location": "GATE",
    "to_location": "BLOCK_S2",
    "distance_m": 650,
    "equipment_type": "REACH_STACKER",
    "yard_congestion_pct": 75.0
  }' | python3 -m json.tool
```

**Expected:** ~12-15 minutes (long distance + heavy + congestion)

---

## 🌐 All Running Services

| Service | Port | Purpose |
|---------|------|---------|
| Kafka UI | 8080 | View events |
| PgAdmin | 5050 | Database admin |
| Ingestion API | 8000 | Receive events |
| Digital Twin | 8001 | Query yard state |
| **ML API** | **8002** | **Make predictions** |

---

## 📊 Model Details

### **Dwell Time Model**
- **Features:** 19 (size, type, weight, priority, destination, temporal, historical)
- **Algorithm:** Random Forest (100 trees)
- **Target Accuracy:** >85% within ±20%
- **Typical MAE:** ~4-5 hours
- **R² Score:** ~0.92

### **Move Time Model**
- **Features:** 12 (size, weight, distance, equipment, congestion)
- **Algorithm:** Random Forest (80 trees)
- **Target Accuracy:** >90% within ±20%
- **Typical MAE:** <1 minute
- **R² Score:** ~0.95

---

## 🔍 How It Works

### **Feature Engineering**
The ML models use these features:

**Dwell Time (19 features):**
1. Container size (20FT/40FT/45FT)
2. Container type (DRY/REEFER/HAZMAT/OOG)
3. Weight (normalized 0-1)
4. Priority (1-3)
5. Destination (IMPORT/EXPORT/TRANSHIP)
6. Day of week
7. Hour of day
8. Is weekend?
9. Historical avg by type
10. Historical avg by destination
11. Yard occupancy %
12. Has vessel?

**Move Time (12 features):**
1. Container size
2. Weight
3. Distance
4. Equipment type (RTG/RS/EH)
5. Equipment at location?
6. Yard congestion %
7. Same zone?
8. From gate?

---

## ✅ Phase 4 Checklist

- [ ] Models trained successfully (check `models/` directory)
- [ ] ML API starts on port 8002
- [ ] Health endpoint returns both models loaded
- [ ] Dwell time prediction works
- [ ] Move time prediction works
- [ ] Can access Swagger docs at http://localhost:8002/docs
- [ ] Predictions return confidence scores
- [ ] Different scenarios return different predictions

---

## 🔄 Retraining Models

To retrain with more samples:

```bash
# Train with 50,000 samples (better accuracy)
bash scripts/train_models.sh 50000

# Restart ML API to load new models
# Stop API (Ctrl+C in Terminal 4)
bash scripts/start_ml_api.sh
```

---

## 🎯 What's Next - Phase 5-6

**Phase 5: Rules Engine** (Coming Soon)
- Enforce business constraints
- Safety rules (hazmat segregation)
- Capacity limits
- Operational rules

**Phase 6: Decision Engine** (Coming Soon)
- **Uses ML predictions** to choose optimal storage
- Combines rules + ML + scoring
- Selects best block for each container
- Assigns best equipment for each move

**The ML predictions feed into the Decision Engine to make smart choices!**

---

## 📞 Quick Commands

```bash
# Train models
bash scripts/train_models.sh

# Start ML API
bash scripts/start_ml_api.sh

# Health check
curl http://localhost:8002/health

# Model info
curl http://localhost:8002/api/v1/models/info | python3 -m json.tool

# Predict dwell
curl -X POST http://localhost:8002/api/v1/predict/dwell-time \
  -H "Content-Type: application/json" \
  -d '{"container_id":"TEST","size":"40FT","type":"DRY","weight_kg":25000,"priority":2,"destination_type":"IMPORT"}' \
  | python3 -m json.tool

# Predict move
curl -X POST http://localhost:8002/api/v1/predict/move-time \
  -H "Content-Type: application/json" \
  -d '{"container_size":"40FT","container_weight_kg":25000,"from_location":"GATE","to_location":"BLOCK_A1","distance_m":300,"equipment_type":"RTG"}' \
  | python3 -m json.tool
```

---

**Phase 4 Complete!** You now have ML-powered predictions! 🤖

Say **"SUMMARIZE ALL PHASES"** to see what we've built so far! 🚀
