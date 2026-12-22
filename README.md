# 🎯 ATYard - AI-Powered Automated Terminal Yard Management

 
**Status:** ✅ Infrastructure Ready  
**License:** MIT

---

## 🌟 What is ATYard?

ATYard is an **event-driven, AI-powered yard management system** for container terminals that combines:

- **Real-time Digital Twin** - Accurate representation of yard state
- **Machine Learning** - Predictive insights for dwell time and operations
- **Rules Engine** - Business constraint enforcement
- **Decision Engine** - Optimal storage location and equipment selection
- **Feedback Loop** - Continuous learning and improvement

### The Problem We Solve

**Before ATYard:**
- ❌ Manual decisions on container storage locations
- ❌ Random equipment assignment
- ❌ No prediction of container dwell times
- ❌ No learning from past operations
- ❌ Inefficient movements, high costs

**After ATYard:**
- ✅ Automatic optimal storage location selection
- ✅ Intelligent equipment assignment
- ✅ Predictive planning capabilities
- ✅ Continuous learning from operations
- ✅ Minimized travel time and operational costs

---

## 📸 Screenshots

### Docker Compose services running
![Docker Compose services running](docs/screenshots/docker_services.png)

### Kafka UI with topics
![Kafka UI showing topics](docs/screenshots/kafka_ui_topics.png)

### Event Ingestion Swagger UI
![Event Ingestion Swagger UI](docs/screenshots/event_ingestion_swagger.png)

### Decision Engine Swagger UI
![Decision Engine Swagger UI](docs/screenshots/decision_engine_swagger.png)

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                  INPUT LAYER                            │
│  (Gate Systems, Vessel Schedule, Equipment GPS)         │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│             EVENT INGESTION SERVICE                     │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│                  KAFKA EVENT BUS                        │
│        (10 topics, 3 brokers, replicated)              │
└────────────────────┬────────────────────────────────────┘
                     │
          ┌──────────┼──────────┐
          ▼          ▼          ▼
    ┌─────────┐ ┌────────┐ ┌─────────┐
    │Digital  │ │  ML    │ │ Rules   │
    │  Twin   │ │Service │ │ Engine  │
    └────┬────┘ └───┬────┘ └────┬────┘
         │          │           │
         └──────────┼───────────┘
                    ▼
          ┌──────────────────┐
          │ Decision Engine  │
          └────────┬─────────┘
                   ▼
          ┌──────────────────┐
          │Task Orchestrator │
          └────────┬─────────┘
                   ▼
          ┌──────────────────┐
          │Equipment         │
          │ Dispatcher       │
          └────────┬─────────┘
                   ▼
          ┌──────────────────┐
          │  Feedback Loop   │
          └──────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites

- Docker 20.10+
- Docker Compose 2.0+
- Python 3.11+

### Installation (5 Minutes)

```bash
# 1. Clone repository
git clone https://github.com/your-org/atyard.git
cd atyard

# 2. Set up environment
cp docker/.env.example docker/.env

# 3. Start infrastructure
bash scripts/start_all.sh

# 4. Install Python dependencies
pip install -r requirements.txt
```

**That's it!** Infrastructure is now running.

---

## 📦 What's Included (Phase 1)

### Infrastructure Services

- ✅ **Apache Kafka** - 3-broker cluster for event streaming
- ✅ **Zookeeper** - Kafka coordination
- ✅ **PostgreSQL 15** - Primary database with complete schema
- ✅ **Redis** - Caching layer for Digital Twin
- ✅ **Kafka UI** - Web interface for Kafka management
- ✅ **PgAdmin** - Web interface for PostgreSQL

### Database

- **12 Tables** - Complete schema with indexes and triggers
- **20 Yard Blocks** - Pre-configured storage areas (2,070 slots)
- **15 Equipment Units** - RTGs, Reach Stackers, Empty Handlers, Yard Trucks
- **Views & Triggers** - For efficient querying and automation

### Kafka Topics

- **10 Topics** - Properly configured with replication
- **Event Schema** - 79 event types defined
- **Consumer Groups** - Pre-configured for each service

### Configuration System

- **Centralized Settings** - Environment-based configuration
- **Type Safety** - Pydantic-based settings
- **Easy Overrides** - Via .env file

---

## 📊 System Capabilities

### Current (Phase 1)

- [x] Complete infrastructure setup
- [x] Database with seed data
- [x] Kafka event bus
- [x] Event schema definitions
- [x] Configuration system

### Coming Soon (Phase 2-9)

- [ ] Event Ingestion API (Phase 2)
- [ ] Real-time Digital Twin (Phase 3)
- [ ] ML Prediction Service (Phase 4-5)
- [ ] Rules & Decision Engines (Phase 6)
- [ ] Task Orchestration (Phase 7)
- [ ] Feedback Loop (Phase 8)
- [ ] REST API Gateway (Phase 9)

---

## 🗂️ Project Structure

```
atyard/
├── docker/                     # Infrastructure
│   ├── docker-compose.yml
│   └── .env.example
│
├── database/                   # Database migrations & seeds
│   └── migrations/
│       ├── 001_create_tables.sql
│       ├── 002_seed_blocks.sql
│       └── 003_seed_equipment.sql
│
├── config/                     # Configuration
│   ├── settings.py
│   ├── database.py
│   └── kafka_config.py
│
├── shared/                     # Shared components
│   └── events.py              # Event schemas
│
├── services/                   # Microservices (coming in Phase 2+)
│   ├── event-ingestion/
│   ├── digital-twin/
│   ├── ml-service/
│   ├── rules-engine/
│   ├── decision-engine/
│   ├── task-orchestrator/
│   ├── equipment-dispatcher/
│   └── feedback-analyzer/
│
├── scripts/                    # Utility scripts
│   ├── start_all.sh
│   ├── stop_all.sh
│   └── create_topics.sh
│
├── docs/
│   └── screenshots/           # Images used in this README
│
└── requirements.txt           # Python dependencies
```

---

## 🔧 Technology Stack

### Backend
- **Python 3.11+** - Primary language
- **FastAPI** - REST API framework
- **SQLAlchemy** - ORM
- **Pydantic** - Data validation

### Infrastructure
- **Apache Kafka** - Event streaming
- **PostgreSQL 15** - Database
- **Redis** - Caching
- **Docker** - Containerization

### Machine Learning (Phase 4+)
- **Scikit-learn** - ML models
- **Pandas/NumPy** - Data processing

---

## 📖 Documentation

- **[Phase 1 README](README_PHASE1.md)** - Infrastructure setup guide
- **[Complete Roadmap](ATYARD_COMPLETE_ROADMAP.md)** - Full implementation plan
- **Database Schema** - See `database/migrations/001_create_tables.sql`
- **Event Catalog** - See `shared/events.py`

---

## 🎯 Key Features

### Event-Driven Architecture
- All state changes captured as immutable events
- Complete audit trail
- Event replay capability
- Scalable and decoupled services

### Hybrid AI Decision Making
- **Rules Engine** - Ensures safety and business constraints
- **ML Models** - Optimizes within valid choices
- **Explainable** - Every decision has clear reasoning

### Real-Time Digital Twin (Phase 3)
- In-memory yard state (<10ms queries)
- Database synchronization
- Snapshot capabilities

### Self-Improving System (Phase 8)
- Continuous feedback collection
- Automated model retraining
- Performance tracking

---

## 📈 Performance Targets

| Metric | Target | Phase |
|--------|--------|-------|
| Event Processing Latency | <100ms | Phase 2 |
| Decision Making Time | <500ms | Phase 6 |
| State Query Time | <10ms | Phase 3 |
| ML Prediction Accuracy | >85% | Phase 5 |
| Task Completion Rate | >98% | Phase 7 |

---

## 🧪 Testing

```bash
# Run all tests (coming in later phases)
pytest

# Run specific test suite
pytest tests/unit/
pytest tests/integration/

# Run with coverage
pytest --cov=services --cov-report=html
```

---

## 🔌 API Endpoints (Phase 9)

```
POST   /api/v1/events/gate          # Container arrival
GET    /api/v1/yard/status          # Current yard state
GET    /api/v1/containers/{id}      # Container details
GET    /api/v1/tasks                # Task list
GET    /api/v1/equipment/status     # Equipment availability
POST   /api/v1/tasks/manual         # Manual task creation
```

---

## 🛠️ Development

### Running Locally

```bash
# Start infrastructure
bash scripts/start_all.sh

# Run a specific service (example for Phase 2+)
cd services/digital-twin
python main.py

# Run with auto-reload
uvicorn main:app --reload
```

### Environment Variables

See `docker/.env.example` for all configuration options.

Key variables:
- `POSTGRES_*` - Database connection
- `KAFKA_BOOTSTRAP_SERVERS` - Kafka brokers
- `ML_*` - ML model settings
- `DECISION_*` - Decision engine weights

---

## 📞 Support & Community

### Useful Commands

```bash
# View all logs
docker-compose -f docker/docker-compose.yml logs -f

# Access database
docker exec -it atyard-postgres psql -U atyard_user -d atyard

# Check Kafka topics
docker exec atyard-kafka-1 kafka-topics --list --bootstrap-server kafka-1:9092

# Stop everything
bash scripts/stop_all.sh
```

### Monitoring

- **Kafka UI:** http://localhost:8080
- **PgAdmin:** http://localhost:5050

---

## 🗺️ Roadmap

- [x] **Phase 1** - Infrastructure Setup (Complete)
- [ ] **Phase 2** - Event Ingestion (Weeks 3-4)
- [ ] **Phase 3** - Digital Twin (Weeks 5-6)
- [ ] **Phase 4-5** - ML Service (Weeks 7-9)
- [ ] **Phase 6** - Decision Making (Weeks 10-11)
- [ ] **Phase 7** - Task Orchestration (Weeks 12-13)
- [ ] **Phase 8** - Feedback Loop (Weeks 14-15)
- [ ] **Phase 9** - API Gateway (Weeks 16-17)

**Total Timeline:** 20 weeks to production-ready system

---

## 🤝 Contributing

Contributions welcome! Please read CONTRIBUTING.md first.

### Development Workflow

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

---

## 📄 License

This project is licensed under the MIT License - see LICENSE file for details.

---

## 🙏 Acknowledgments

- Built with modern event-driven architecture principles
- Inspired by real-world container terminal operations
- Designed for scalability and production use

---

## 📬 Contact

**Harshit Chaudhry**

[![GitHub](https://img.shields.io/badge/GitHub-Harshit--Chaudhry-181717?logo=github)](https://github.com/Harshit-Chaudhry)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2)](https://www.linkedin.com/in/defquant-chaudhary/)

- **Repository:** [https://github.com/your-org/atyard](https://github.com/Harshit-Chaudhry/atyard)

---

**Ready to revolutionize yard management with AI! 🚀**

*For detailed setup instructions, see [README_PHASE1.md](README_PHASE1.md)*