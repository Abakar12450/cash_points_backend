import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

# Charger les variables d'environnement (.env ou Render)
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")  # Exemple: postgresql+psycopg://user:pass@host:5432/dbname

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL manquant. Configure .env ou Render.")

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
    future=True,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()