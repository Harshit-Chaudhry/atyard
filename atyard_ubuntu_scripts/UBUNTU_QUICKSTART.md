# 🐧 ATYard on Ubuntu/WSL - Quick Start Guide

## 📋 Prerequisites

1. **Ubuntu/WSL** (Ubuntu 20.04+ or WSL2)
2. **Docker Desktop** with WSL2 integration enabled
3. **Python 3.9+** (usually pre-installed)

---

## 🚀 One-Time Setup

### **Step 1: Navigate to Project**

```bash
cd /mnt/d/Saker/atyard
# Or wherever your project is located
```

### **Step 2: Run Setup Script**

```bash
bash scripts/setup.sh
```

This will:
- ✅ Make all scripts executable
- ✅ Check Python installation
- ✅ Install python3-venv if needed
- ✅ Create virtual environment
- ✅ Install all dependencies
- ✅ Verify Docker access

---

## 🎬 Running the Demo

### **Terminal 1: Start Infrastructure**

```bash
cd /mnt/d/Saker/atyard
bash scripts/start_all.sh
```

**Wait for:** "✓ Infrastructure Started Successfully!"

---

### **Terminal 2: Train Models (First Time Only)**

```bash
cd /mnt/d/Saker/atyard
bash scripts/train_models.sh
```

**Wait for:** "✓ Training Complete!"

---

### **Terminal 3: Start Ingestion API**

```bash
cd /mnt/d/Saker/atyard
bash scripts/start_ingestion_api.sh
```

**Wait for:** "Uvicorn running on http://0.0.0.0:8000"

---

### **Terminal 4: Start Digital Twin**

```bash
cd /mnt/d/Saker/atyard
bash scripts/start_digital_twin.sh
```

**Wait for:** "Digital Twin API ready!"

---

### **Terminal 5: Start ML Service**

```bash
cd /mnt/d/Saker/atyard
bash scripts/start_ml_api.sh
```

**Wait for:** "✓ Dwell time model loaded"

---

### **Terminal 6: Start Rules Engine**

```bash
cd /mnt/d/Saker/atyard
bash scripts/start_rules_engine.sh
```

**Wait for:** "Rules Engine API ready!"

---

### **Terminal 7: Start Decision Engine**

```bash
cd /mnt/d/Saker/atyard
bash scripts/start_decision_engine.sh
```

**Wait for:** "✓ Digital Twin running", "✓ ML Service running", "✓ Rules Engine running"

---

### **Terminal 8: Testing**

```bash
cd /mnt/d/Saker/atyard
source venv/bin/activate

# Test all services
curl http://localhost:8000/health
curl http://localhost:8001/health
curl http://localhost:8002/health
curl http://localhost:8003/health
curl http://localhost:8004/health

# Send test containers
python simulators/container_simulator.py test

# Make a decision
curl -X POST http://localhost:8004/api/v1/decide/storage-location \
  -H "Content-Type: application/json" \
  -d '{"container_id":"TEST","size":"40FT","type":"DRY","weight_kg":25000,"priority":2,"destination_type":"IMPORT"}' \
  | python -m json.tool
```

---

## 🌐 Web Interfaces

Open in your browser:

- **Swagger UIs:**
  - http://localhost:8000/docs (Ingestion API)
  - http://localhost:8001/docs (Digital Twin)
  - http://localhost:8002/docs (ML Service)
  - http://localhost:8003/docs (Rules Engine)
  - http://localhost:8004/docs (Decision Engine)

- **Infrastructure:**
  - http://localhost:8080 (Kafka UI)
  - http://localhost:5050 (PgAdmin - login: admin@atyard.com / admin)

---

## 🛑 Stopping Everything

```bash
# Press Ctrl+C in each terminal

# Then stop infrastructure
cd /mnt/d/Saker/atyard
bash scripts/stop_all.sh
```

---

## 🔧 Troubleshooting

### **Problem: "docker: command not found"**

Enable Docker Desktop WSL integration:
1. Open Docker Desktop on Windows
2. Settings → Resources → WSL Integration
3. Enable for your Ubuntu distro
4. Apply & Restart

### **Problem: "python3-venv not found"**

```bash
sudo apt update
sudo apt install python3-venv python3-pip
```

### **Problem: "Permission denied"**

```bash
# Make scripts executable
chmod +x scripts/*.sh
```

### **Problem: "Port already in use"**

```bash
# Find what's using the port
sudo lsof -i :8000

# Kill the process
sudo kill -9 <PID>
```

### **Problem: "Module not found"**

```bash
# Activate venv and reinstall
source venv/bin/activate
pip install -r requirements.txt
```

---

## 📝 Quick Reference

### **All Scripts:**

```bash
scripts/setup.sh                    # One-time setup
scripts/start_all.sh                # Start infrastructure
scripts/stop_all.sh                 # Stop infrastructure
scripts/train_models.sh             # Train ML models
scripts/start_ingestion_api.sh      # Port 8000
scripts/start_digital_twin.sh       # Port 8001
scripts/start_ml_api.sh             # Port 8002
scripts/start_rules_engine.sh       # Port 8003
scripts/start_decision_engine.sh    # Port 8004
```

### **Common Commands:**

```bash
# Activate venv
source venv/bin/activate

# Check Docker
docker ps

# View logs
docker logs atyard-postgres
docker logs atyard-kafka-1

# Access PostgreSQL
docker exec -it atyard-postgres psql -U atyard_user -d atyard

# Check Kafka topics
docker exec -it atyard-kafka-1 kafka-topics --list --bootstrap-server localhost:9092
```

---

## ✅ Setup Checklist

- [ ] Docker Desktop running on Windows
- [ ] WSL integration enabled in Docker Desktop
- [ ] Navigated to project directory
- [ ] Ran `bash scripts/setup.sh`
- [ ] Virtual environment created
- [ ] Dependencies installed
- [ ] All scripts executable
- [ ] Ready to demo! 🚀

---

**Your Ubuntu/WSL setup is now complete and optimized!** 🎉
