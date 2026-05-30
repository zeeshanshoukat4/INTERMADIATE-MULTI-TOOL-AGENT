from sqlalchemy import Column, Integer, Text, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from config import DATABASE_URL

Base = declarative_base()

class Log(Base):
    __tablename__ = 'logs'
    id = Column(Integer, primary_key=True, autoincrement=True)
    task = Column(Text)
    result = Column(Text)

# Handle SQLite URL specifically
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

def init_db():
    """Initializes the database and creates tables if they don't exist."""
    Base.metadata.create_all(engine)

def save_to_db(task, result):
    """Saves a task and its result to the database using SQLAlchemy."""
    session = SessionLocal()
    try:
        new_log = Log(task=task, result=result)
        session.add(new_log)
        session.commit()
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()
