from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from app.config import settings


engine = create_engine(settings.DB_URL)

SesisonLocal = sessionmaker(bind=engine, autoflush=False, autocommit= False)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SesisonLocal()
    try:
        yield db
    finally:
        db.close()
        