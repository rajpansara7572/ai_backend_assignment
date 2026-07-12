# Import create_engine which is used to connect to the database
from sqlalchemy import create_engine
# Import sessionmaker and declarative_base for setting up database sessions and models
from sqlalchemy.orm import sessionmaker, declarative_base

# Define the connection string. We use SQLite and store data in a file named 'markdown.db' in the current directory (./)
SQLALCHEMY_DATABASE_URL = "sqlite:///./markdown.db"

# Create the engine, which is the starting point for any SQLAlchemy application.
# It acts as the core interface to the database.
# 'connect_args={"check_same_thread": False}' is specifically needed for SQLite in FastAPI.
# By default, SQLite only allows one thread to communicate with it. FastAPI can use multiple threads,
# so we disable this check to prevent errors when different requests access the database.
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# Create a factory for database sessions.
# 'autocommit=False' means we have to manually commit our changes to the database.
# 'autoflush=False' prevents SQLAlchemy from automatically sending changes to the database before we are ready.
# 'bind=engine' connects this session maker to our SQLite database engine above.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create a base class for our database models.
# Later, we will inherit from this Base class to define our tables (like DocumentNode).
Base = declarative_base()
