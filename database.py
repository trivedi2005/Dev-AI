from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, sessionmaker

SQLALCHEMY_DATABASE_URL = "sqlite:///./blueprints.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Base(DeclarativeBase):
    pass

class SavedBlueprint(Base):
    __tablename__ = "saved_blueprints"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, index=True)
    app_name = Column(String, index=True)
    blueprint_data = Column(Text)

Base.metadata.create_all(bind=engine)
