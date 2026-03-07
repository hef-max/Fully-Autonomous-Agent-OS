"""
Database connection and session management
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from contextlib import contextmanager
from typing import Generator

from config import settings
from memory.models import Base


class Database:
    """Database manager"""
    
    def __init__(self):
        """Initialize database connection"""
        self.engine = create_engine(
            settings.DATABASE_URL,
            pool_size=10,
            max_overflow=20,
            pool_pre_ping=True,
            echo=False  # Set to True for SQL logging
        )
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine
        )
    
    def create_tables(self):
        """Create all tables"""
        Base.metadata.create_all(bind=self.engine)
        print("✅ Database tables created")
    
    def drop_tables(self):
        """Drop all tables (use with caution!)"""
        Base.metadata.drop_all(bind=self.engine)
        print("⚠️ Database tables dropped")
    
    @contextmanager
    def get_session(self) -> Generator[Session, None, None]:
        """Get database session (context manager)"""
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_db(self) -> Session:
        """Get database session (for dependency injection)"""
        db = self.SessionLocal()
        try:
            return db
        finally:
            db.close()


# Global database instance
db_manager = Database()


def init_database():
    """Initialize database (create tables)"""
    try:
        db_manager.create_tables()
        print("✅ Database initialized successfully")
    except Exception as e:
        print(f"❌ Database initialization error: {e}")
        raise


def get_db_session() -> Generator[Session, None, None]:
    """Dependency for FastAPI"""
    with db_manager.get_session() as session:
        yield session
