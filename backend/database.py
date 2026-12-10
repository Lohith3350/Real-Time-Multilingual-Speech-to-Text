import os
from datetime import datetime, timezone
from sqlalchemy import create_engine, Column, Integer, Text, String, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker

# Defaults to SQLite locally; set DATABASE_URL to your PostgreSQL URI in production
# Example: postgresql://user:password@localhost:5432/procucev_stt
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./transcriptions.db")

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Transcription(Base):
    __tablename__ = "transcriptions"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), default="Untitled Session")
    content = Column(Text, nullable=False)
    detected_languages = Column(String(100), default="en/hi")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()