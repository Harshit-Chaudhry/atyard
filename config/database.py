"""
ATYard Database Connection Module
SQLAlchemy engine and session management
"""

from typing import Generator
from sqlalchemy import create_engine, event
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool

from config.settings import settings

# ============================================================
# DATABASE ENGINE
# ============================================================

# Create SQLAlchemy engine with connection pooling
engine = create_engine(
    settings.database_url,
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,  # Verify connections before using
    pool_recycle=3600,  # Recycle connections after 1 hour
    echo=settings.app_debug,  # Log SQL statements in debug mode
)

# ============================================================
# SESSION FACTORY
# ============================================================

# Create session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# ============================================================
# BASE CLASS FOR MODELS
# ============================================================

Base = declarative_base()

# ============================================================
# DATABASE SESSION DEPENDENCY
# ============================================================

def get_db() -> Generator[Session, None, None]:
    """
    Dependency for getting database session in FastAPI endpoints
    
    Usage:
        @app.get("/items")
        def get_items(db: Session = Depends(get_db)):
            return db.query(Item).all()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ============================================================
# DATABASE UTILITIES
# ============================================================

def init_db() -> None:
    """
    Initialize database - create all tables
    Use this for development/testing. For production, use Alembic migrations.
    """
    Base.metadata.create_all(bind=engine)


def drop_db() -> None:
    """
    Drop all tables - USE WITH CAUTION
    Only for development/testing
    """
    if settings.app_env == "production":
        raise RuntimeError("Cannot drop database in production!")
    
    Base.metadata.drop_all(bind=engine)


def check_db_connection() -> bool:
    """
    Check if database connection is working
    
    Returns:
        bool: True if connection successful, False otherwise
    """
    try:
        with engine.connect() as conn:
            conn.execute("SELECT 1")
        return True
    except Exception as e:
        print(f"Database connection failed: {e}")
        return False


# ============================================================
# CONNECTION EVENTS
# ============================================================

@event.listens_for(engine, "connect")
def receive_connect(dbapi_conn, connection_record):
    """Event listener for new database connections"""
    # Set PostgreSQL search path or other connection-level settings
    pass


@event.listens_for(engine, "checkout")
def receive_checkout(dbapi_conn, connection_record, connection_proxy):
    """Event listener for connection checkout from pool"""
    # Could add connection validation logic here
    pass
