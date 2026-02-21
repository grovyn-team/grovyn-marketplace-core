import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv  import load_dotenv
from sqlalchemy.ext.declarative import declarative_base

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if DATABASE_URL is None:
    raise Exception("DATABASE_URL is not set")

# Conditional connect_args: only use check_same_thread for SQLite
connect_args = {}
if DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(
    DATABASE_URL, 
    connect_args=connect_args,  # Now conditional!
    pool_pre_ping=True,
    echo= True
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# if DATABASE_URL is None:
#     raise Exception("DATABASE_URL is not set")

# engine = create_engine(
#     DATABASE_URL, connect_args={"check_same_thread": False},
#     pool_pre_ping=True
# )

# SessionLocal = sessionmaker(
#     autocommit=False,
#     autoflush=False,
#     bind=engine
# )
# Base = declarative_base()
