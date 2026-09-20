from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime, timezone
from uuid import UUID

# Telemetry sub-models

class TelemetryData(BaseModel):
    pack_voltage: float
    battery_temp_c: float
    motor_rpm: int
    inverter_temp_c: float

class HealthScores(BaseModel):
    battery_health: float
    motor_health: float
    controller_health: float

class PredictiveMaintenance(BaseModel):
    rul_hours: float
    failure_prediction: str

# Main telemetry ingest contract
class TelemetryIngestRequest(BaseModel):
    # Validate incoming JSON payloads from the Vehicle Health and Predictive Maintenance systems.
    vehicle_id: UUID
    vin: str = Field(..., min_length=17, max_length=17, description="17-character Vehicle Identification Number")
    timestamp: datetime
    telemetry: TelemetryData
    health_scores: HealthScores
    predictive_maintenance: PredictiveMaintenance
    active_dtcs: List[str] = Field(default_factory=list, description="List of active Diagnostic Trouble Codes")

# Conversation management contracts

class ChatSessionCreate(BaseModel):
    # initialize a new diagnostic chat session
    technician_id: str
    vehicle_id: UUID
    active_dtc: Optional[str] = None

class ChatMessage(BaseModel):
    # indiidual messages within a session
    sender: str = Field(..., pattern="^(technician|assistant)$", description="Must be either 'techinician' or 'assistant'")
    content: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ChatQueryRequest(BaseModel):
    # payload sent by technician when asking a question
    session_id: UUID
    query: str