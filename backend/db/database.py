from sqlalchemy import create_engine # to create database connection with fastapi
#database operations perform karne ke liye db session chahiye.
#declarative base: Ye ek base class create karta hai jise inherit karke hum SQLAlchemy database models define karte hain
from sqlalchemy.orm import sessionmaker, declarative_base 

# 1. Database ka address (SQLite file root folder mein banegi)
SQLALCHEMY_DATABASE_URL = "sqlite:///./eventbook.db"

# 2. Engine: Python aur SQLite ke beech ka main connection bridge
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}  # FastAPI ke multiple threads allow karne ke liye
)

# 3. SessionLocal: Har API request ke liye naya DB session banane ki factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 4. Base: Is class ko inherit karke hum apne database tables (models) banayenge
Base = declarative_base()

# 5. Dependency: Har request pe DB session open karega aur kaam hone par close karega
def get_db():
    db = SessionLocal()
    try:
        yield db       # Request ko active DB session dega
    finally:
        db.close()     # Request khatam (ya crash) hone par connection safely band karega