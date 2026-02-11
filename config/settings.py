"""
ATYard Configuration Settings
Centralized configuration management using Pydantic Settings
"""

from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # ============================================================
    # APPLICATION
    # ============================================================
    app_env: str = Field(default="development", env="APP_ENV")
    app_debug: bool = Field(default=True, env="APP_DEBUG")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    
    # ============================================================
    # API
    # ============================================================
    api_host: str = Field(default="0.0.0.0", env="API_HOST")
    api_port: int = Field(default=8000, env="API_PORT")
    api_workers: int = Field(default=4, env="API_WORKERS")
    
    # ============================================================
    # POSTGRESQL
    # ============================================================
    postgres_host: str = Field(default="localhost", env="POSTGRES_HOST")
    postgres_port: int = Field(default=5432, env="POSTGRES_PORT")
    postgres_db: str = Field(default="atyard", env="POSTGRES_DB")
    postgres_user: str = Field(default="atyard_user", env="POSTGRES_USER")
    postgres_password: str = Field(default="atyard_secure_pass_2026", env="POSTGRES_PASSWORD")
    
    @property
    def database_url(self) -> str:
        """Construct PostgreSQL connection URL"""
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )
    
    @property
    def async_database_url(self) -> str:
        """Construct async PostgreSQL connection URL"""
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )
    
    # ============================================================
    # REDIS
    # ============================================================
    redis_host: str = Field(default="localhost", env="REDIS_HOST")
    redis_port: int = Field(default=6379, env="REDIS_PORT")
    redis_password: str = Field(default="redis_pass_2026", env="REDIS_PASSWORD")
    redis_db: int = Field(default=0, env="REDIS_DB")
    
    @property
    def redis_url(self) -> str:
        """Construct Redis connection URL"""
        return f"redis://:{self.redis_password}@{self.redis_host}:{self.redis_port}/{self.redis_db}"
    
    # ============================================================
    # KAFKA
    # ============================================================
    kafka_bootstrap_servers: str = Field(
        default="localhost:19092,localhost:19093,localhost:19094",
        env="KAFKA_BOOTSTRAP_SERVERS"
    )
    kafka_security_protocol: str = Field(default="PLAINTEXT", env="KAFKA_SECURITY_PROTOCOL")
    kafka_auto_offset_reset: str = Field(default="earliest", env="KAFKA_AUTO_OFFSET_RESET")
    kafka_enable_auto_commit: bool = Field(default=False, env="KAFKA_ENABLE_AUTO_COMMIT")
    kafka_max_poll_records: int = Field(default=500, env="KAFKA_MAX_POLL_RECORDS")
    
    @property
    def kafka_servers_list(self) -> list:
        """Get Kafka bootstrap servers as list"""
        return self.kafka_bootstrap_servers.split(",")
    
    # ============================================================
    # KAFKA TOPICS
    # ============================================================
    topic_container_events: str = "container-events"
    topic_equipment_events: str = "equipment-events"
    topic_task_events: str = "task-events"
    topic_decision_events: str = "decision-events"
    topic_ml_events: str = "ml-events"
    topic_feedback_events: str = "feedback-events"
    topic_exception_events: str = "exception-events"
    topic_twin_state_events: str = "twin-state-events"
    topic_rules_events: str = "rules-events"
    topic_dlq_events: str = "dlq-events"
    
    # ============================================================
    # ML MODEL
    # ============================================================
    ml_model_path: str = Field(default="/app/models", env="ML_MODEL_PATH")
    ml_retrain_threshold_samples: int = Field(default=1000, env="ML_RETRAIN_THRESHOLD_SAMPLES")
    ml_retrain_threshold_accuracy: float = Field(default=0.80, env="ML_RETRAIN_THRESHOLD_ACCURACY")
    ml_retrain_interval_days: int = Field(default=30, env="ML_RETRAIN_INTERVAL_DAYS")
    
    # ============================================================
    # DIGITAL TWIN
    # ============================================================
    twin_sync_interval_seconds: int = Field(default=60, env="TWIN_SYNC_INTERVAL_SECONDS")
    twin_snapshot_interval_seconds: int = Field(default=300, env="TWIN_SNAPSHOT_INTERVAL_SECONDS")
    twin_use_redis_cache: bool = Field(default=True, env="TWIN_USE_REDIS_CACHE")
    
    # ============================================================
    # DECISION ENGINE WEIGHTS
    # ============================================================
    # Storage location scoring weights
    decision_storage_distance_weight: float = Field(default=0.40, env="DECISION_STORAGE_DISTANCE_WEIGHT")
    decision_storage_utilization_weight: float = Field(default=0.30, env="DECISION_STORAGE_UTILIZATION_WEIGHT")
    decision_storage_dwell_weight: float = Field(default=0.20, env="DECISION_STORAGE_DWELL_WEIGHT")
    decision_storage_zone_weight: float = Field(default=0.10, env="DECISION_STORAGE_ZONE_WEIGHT")
    
    # Equipment selection scoring weights
    decision_equipment_distance_weight: float = Field(default=0.50, env="DECISION_EQUIPMENT_DISTANCE_WEIGHT")
    decision_equipment_battery_weight: float = Field(default=0.20, env="DECISION_EQUIPMENT_BATTERY_WEIGHT")
    decision_equipment_availability_weight: float = Field(default=0.20, env="DECISION_EQUIPMENT_AVAILABILITY_WEIGHT")
    decision_equipment_capability_weight: float = Field(default=0.10, env="DECISION_EQUIPMENT_CAPABILITY_WEIGHT")
    
    decision_timeout_seconds: int = Field(default=5, env="DECISION_TIMEOUT_SECONDS")
    
    # ============================================================
    # TASK ORCHESTRATOR
    # ============================================================
    task_max_retries: int = Field(default=3, env="TASK_MAX_RETRIES")
    task_retry_delay_seconds: int = Field(default=30, env="TASK_RETRY_DELAY_SECONDS")
    task_timeout_seconds: int = Field(default=600, env="TASK_TIMEOUT_SECONDS")
    
    # ============================================================
    # MONITORING
    # ============================================================
    prometheus_enabled: bool = Field(default=False, env="PROMETHEUS_ENABLED")
    prometheus_port: int = Field(default=9090, env="PROMETHEUS_PORT")
    grafana_enabled: bool = Field(default=False, env="GRAFANA_ENABLED")
    grafana_port: int = Field(default=3000, env="GRAFANA_PORT")
    
    # ============================================================
    # SECURITY
    # ============================================================
    jwt_secret_key: str = Field(
        default="your-super-secret-jwt-key-change-this-in-production",
        env="JWT_SECRET_KEY"
    )
    jwt_algorithm: str = Field(default="HS256", env="JWT_ALGORITHM")
    jwt_expire_minutes: int = Field(default=60, env="JWT_EXPIRE_MINUTES")
    
    # ============================================================
    # EXTERNAL INTEGRATIONS
    # ============================================================
    gate_system_url: Optional[str] = Field(default=None, env="GATE_SYSTEM_URL")
    gate_system_api_key: Optional[str] = Field(default=None, env="GATE_SYSTEM_API_KEY")
    
    tos_url: Optional[str] = Field(default=None, env="TOS_URL")
    tos_api_key: Optional[str] = Field(default=None, env="TOS_API_KEY")
    
    equipment_control_url: Optional[str] = Field(default=None, env="EQUIPMENT_CONTROL_URL")
    equipment_control_api_key: Optional[str] = Field(default=None, env="EQUIPMENT_CONTROL_API_KEY")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_settings() -> Settings:
    """Get application settings instance"""
    return settings


def is_production() -> bool:
    """Check if running in production environment"""
    return settings.app_env.lower() == "production"


def is_development() -> bool:
    """Check if running in development environment"""
    return settings.app_env.lower() == "development"
