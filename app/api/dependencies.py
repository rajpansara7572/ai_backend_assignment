from app.db.database import SessionLocal

def get_db():
    """
    Dependency function to provide a database session for FastAPI endpoints.
    Ensures that the database session is closed after the request finishes.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
