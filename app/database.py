"""Database setup and session management"""
from sqlalchemy import create_engine, Column, String, Integer, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from app.config import DATABASE_URL

# Create database engine
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


class AnalysisResult(Base):
    """Database model for storing analysis results"""
    __tablename__ = "analysis_results"

    result_id = Column(String, primary_key=True, index=True)
    score = Column(Integer)
    matched_keywords = Column(Text)  # JSON string
    missing_keywords = Column(Text)  # JSON string
    suggestions = Column(Text)


def get_db() -> Session:
    """Dependency for getting database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)

