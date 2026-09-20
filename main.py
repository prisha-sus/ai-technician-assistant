from fastapi import FastAPI, Depends, HTTPException, Security
from fastapi.security.api_key import APIKeyHeader
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import uuid
import os

# Import local files
import app.models.domain as domain
import app.models.schemas as schemas
from app.models.database import get_db

# Initialize FastAPI application
app = FastAPI(
    title="AI Technician Assistant API",
    description="Backend service for vehicle telemetry interpretation and diognostic RAG workflow.",
    version="0.1.0"
)

# --- SECURITY SETUP ---
API_KEY_NAME = "X-API-Key"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

# In a real environment, load this from .env. For now, we hardcode a test key.
VALID_API_KEYS = {"elespa-test-key-2026"}
env_api_key = os.getenv("API_KEY")
if env_api_key:
    VALID_API_KEYS.add(env_api_key)

def get_api_key(api_key_header: str = Security(api_key_header)):
    if api_key_header and api_key_header in VALID_API_KEYS:
        return api_key_header
    raise HTTPException(status_code=403, detail="Could not validate API credentials")

# Enable CORS (Allow cross-rigin requests during local development)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True, 
    allow_methods=["*"], # Allow GET, POST, OPTIONS, etc.
    allow_headers=["*"]
)

from sqlalchemy import text

@app.get("/health", tags=["Health Check"])
def health_check(db: Session = Depends(get_db)):
    try:
        # Pings PostgreSQL to ensure active connectivity
        db.execute(text("SELECT 1"))
        db_status = "healthy"
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"

    return {
        "status": "ok" if db_status == "healthy" else "error",
        "database": db_status,
        "service": "AI Technician Assistant API"
    }

# Telemetry Endpoint

@app.post("/telemetry/ingest", tags=["Telemetry"])
def ingest_telemetry(
    payload: schemas.TelemetryIngestRequest, 
    db: Session = Depends(get_db),
    api_key: str = Depends(get_api_key)):
    # 1. Check if vehicle exists; if not, create a synthetic one for testing
    vehicle = db.query(domain.Vehicle).filter(domain.Vehicle.vehicle_id == payload.vehicle_id).first()
    
    if not vehicle:
        vehicle = domain.Vehicle(
            vehicle_id=payload.vehicle_id,
            vin=payload.vin,
            model_name="Elespa HEV-Test",
            manufacture_year=2026,
            powertrain_type="Parallel Hybrid"
        )
        db.add(vehicle)
        db.commit()
        db.refresh(vehicle)
        
    # 2. Map payload to the SQLAlchemy TelemetryLog model
    new_log = domain.TelemetryLog(
        vehicle_id=vehicle.vehicle_id,
        timestamp=payload.timestamp,
        active_dtcs=payload.active_dtcs,
        battery_health_score=payload.health_scores.battery_health,
        motor_health_score=payload.health_scores.motor_health,
        controller_health_score=payload.health_scores.controller_health,
        rul_estimate_hours=payload.predictive_maintenance.rul_hours,
        raw_telemetry=payload.telemetry.model_dump() # Convert Pydantic sub-model to dict for JSONB
    )
    
    db.add(new_log)
    db.commit()
    db.refresh(new_log)
    
    return {
        "status": "success", 
        "message": "Telemetry snapshot saved.", 
        "log_id": new_log.log_id,
        "vehicle_id": vehicle.vehicle_id
    }

@app.get("/telemetry/{vehicle_id}/latest", tags=["Telemetry"])
def get_latest_telemetry(
    vehicle_id: uuid.UUID, 
    db: Session = Depends(get_db),
    api_key: str = Depends(get_api_key)
):
    # Fetch the most recent telemetry log for the requested vehicle
    latest_log = db.query(domain.TelemetryLog)\
        .filter(domain.TelemetryLog.vehicle_id == vehicle_id)\
        .order_by(domain.TelemetryLog.timestamp.desc())\
        .first()
        
    if not latest_log:
        raise HTTPException(status_code=404, detail="No telemetry records found for this vehicle.")
        
    return {
        "log_id": latest_log.log_id,
        "timestamp": latest_log.timestamp,
        "active_dtcs": latest_log.active_dtcs,
        "health_scores": {
            "battery": latest_log.battery_health_score,
            "motor": latest_log.motor_health_score,
            "controller": latest_log.controller_health_score
        },
        "rul_estimate_hours": latest_log.rul_estimate_hours,
        "raw_telemetry": latest_log.raw_telemetry
    }

# --- CONVERSATION MANAGEMENT ENDPOINTS ---

@app.post("/chat/sessions", tags=["Conversation"])
def create_chat_session(
    payload: schemas.ChatSessionCreate, 
    db: Session = Depends(get_db),
    api_key: str = Depends(get_api_key)
):
    # 1. Verify the vehicle exists before starting a session
    vehicle = db.query(domain.Vehicle).filter(domain.Vehicle.vehicle_id == payload.vehicle_id).first()
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found.")
        
    # 2. Initialize the chat session
    new_session = domain.ChatSession(
        technician_id=payload.technician_id,
        vehicle_id=payload.vehicle_id,
        active_dtc=payload.active_dtc
    )
    
    db.add(new_session)
    db.commit()
    db.refresh(new_session)
    
    return {
        "status": "success",
        "session_id": new_session.session_id,
        "started_at": new_session.started_at,
        "message": "Chat session initialized."
    }

@app.get("/chat/sessions/{session_id}/messages", tags=["Conversation"])
def get_chat_history(
    session_id: uuid.UUID,
    db: Session = Depends(get_db),
    api_key: str = Depends(get_api_key)
):
    # 1. Verify session exists
    session = db.query(domain.ChatSession).filter(domain.ChatSession.session_id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found.")
        
    # 2. Fetch messages ordered by creation time
    messages = db.query(domain.ChatMessage)\
        .filter(domain.ChatMessage.session_id == session_id)\
        .order_by(domain.ChatMessage.created_at.asc())\
        .all()
        
    return {
        "session_id": session_id,
        "vehicle_id": session.vehicle_id,
        "active_dtc": session.active_dtc,
        "message_count": len(messages),
        "history": [
            {
                "message_id": msg.message_id,
                "sender": msg.sender,
                "content": msg.content,
                "created_at": msg.created_at
            } for msg in messages
        ]
    }

@app.post("/chat/messages", tags=["Conversation"])
def create_chat_message(
    session_id: uuid.UUID,
    payload: schemas.ChatMessage,
    db: Session = Depends(get_db),
    api_key: str = Depends(get_api_key)
):
    session = db.query(domain.ChatSession).filter(domain.ChatSession.session_id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found.")
        
    new_message = domain.ChatMessage(
        session_id=session_id,
        sender=payload.sender,
        content=payload.content,
        created_at=payload.created_at
    )
    
    db.add(new_message)
    db.commit()
    db.refresh(new_message)
    
    return {
        "status": "success",
        "message_id": new_message.message_id,
        "created_at": new_message.created_at
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)