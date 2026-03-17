import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")


engine: Engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_size=5,
    max_overflow=10
)

print("Loaded URL:", DATABASE_URL)