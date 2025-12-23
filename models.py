from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(255))
    last_name = Column(String(255))
    email = Column(String(255), unique=True, index=True)
    password_hash = Column(String(255))
    created_at = Column(DateTime, default=datetime.now)

    # Relationships (Optional, but good for ORM)
    training_jobs = relationship("TrainingJob", back_populates="owner")
    predictions = relationship("Prediction", back_populates="owner")

class TrainingJob(Base):
    __tablename__ = "training_jobs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    model_name = Column(String(100))
    status = Column(String(50), default="Completed")
    accuracy = Column(String(20))
    created_at = Column(DateTime, default=datetime.now)

    owner = relationship("User", back_populates="training_jobs")

class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    image_name = Column(String(255))
    prediction_result = Column(String(255))
    confidence = Column(String(20))
    created_at = Column(DateTime, default=datetime.now)

    owner = relationship("User", back_populates="predictions")

class Settings(Base):
    __tablename__ = "settings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    model_name = Column(String(100), default="yolo12")
    epochs = Column(Integer, default=50)
    batch_size = Column(Integer, default=32)
    learning_rate = Column(String(50), default="0.001")
    num_classes = Column(Integer, default=10)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
