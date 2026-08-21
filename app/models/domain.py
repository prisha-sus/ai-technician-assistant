from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Float, Numeric, Text, ARRAY
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime, timezone
from .database import Base

class Vehicle(Base):
    __tablename__ = "vehicles"

    vehicle_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    vin = Column(String(17), unique=True, nullable=False)
    model_name = Column(String(50), nullable=False)
    manufacture_year = Column(Integer, nullable=False)
    powertrain_type = Column(String(30), nullable=False)

    # Relationships
    telemetry_logs = relationship("TelemetryLog", back_populates="vehicle")
    chat_sessions = relationship("ChatSession", back_populates="vehicle")

class TelemetryLog(Base):
    __tablename__ = "telemetry_logs"

    log_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    vehicle_id = Column(UUID(as_uuid=True), ForeignKey("vehicle.vehicle_id"))
    timestamp = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    active_dtcs = Column(ARRAY(Text), nullable=True)
    battery_health_score = Column(Numeric(5, 2), nullable=True)
    motor_health_score = Column(Numeric(5, 2), nullable=True)
    controller_health_score = Column(Numeric(5, 2), nullable=True)
    rul_estimate_hours = Column(Numeric(8, 2), nullable=True)
    raw_telemetry = Column(JSONB, nullable=False)

    # relationships
    vehicle = relationship("Vehicle", back_populates="telemetry_logs")

class ChatSession(Base):
    __tablename__ = "chat_sessions"

    session_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    technician_id = Column(String(50), nullable=False)
    vehicle_id = Column(UUID(as_uuid=True), ForeignKey("vehicles.vehicle_id"))
    started_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    active_dtc = Column(String(10), nullable=True)

    # relationships
    vehicle = relationship("Vehicle", back_populates="chat_sessions")
    messages = relationship("ChatMessage", back_propagates="session", cascade="all, delete-orphan")

class ChatMessage(Base):
    __tablename__ = "chat_messages"

    message_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("chat_sessions.session_id", ondelete="CASCADE"))
    sender = Column(String(10), nullable=False) # 'technician' or 'assistant'
    content = Column(Text, nullable=False)
    retrieved_chunk_ids = Column(ARRAY(UUID(as_uuid=True)), nullable=True)
    telemetry_snapshot_id = Column(UUID(as_uuid=True), ForeignKey("telemetry_logs.log_id"), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))

    # relationships
    session = relationship("ChatSession", back_populates="messages")
    