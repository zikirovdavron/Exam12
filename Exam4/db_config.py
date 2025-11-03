from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from decouple import config

SQL_CONNECTION = config("DATABASE_URL")

engine = create_engine(SQL_CONNECTION, echo=False)
SessionLocal=sessionmaker(bind=engine, autoflush=False, autocommit=False)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()