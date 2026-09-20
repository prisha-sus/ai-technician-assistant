import requests
import time
import uuid
import random
from datetime import datetime, timezone

API_URL = "http://localhost:8000/telemetry/ingest"
HEADERS = {
    "X-API-Key": "elespa-test-key-2026",
    "Content-Type": "application/json"
}

TEST_VEHICLE_ID = "123e4567-e89b-12d3-a456-426614174000"

def generate_mock_payload():
    return {
        "vehicle_id": TEST_VEHICLE_ID,
        "vin": "ELESPA2026HEV0001",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "telemetry": {
            "pack_voltage": round(random.uniform(320.0, 360.0), 2),
            "battery_temp_c": round(random.uniform(45.0, 65.0), 2),
            "motor_rpm": random.randint(1000, 4000),
            "inverter_temp_c": round(random.uniform(50.0, 75.0), 2)
        },
        "health_scores": {
            "battery_health": round(random.uniform(70.0, 85.0), 1),
            "motor_health": 95.0,
            "controller_health": 90.0
        },
        "predictive_maintenance": {
            "rul_hours": 120.5,
            "failure_prediction": "Thermal runaway risk under high load"
        },
        "active_dtcs": ["P0A80", "P0A7F"]
    }

if __name__ == "__main__":
    print("Starting synthetic telemetry stream... Press Ctrl+C to stop.")
    while True:
        payload = generate_mock_payload()
        try:
            res = requests.post(API_URL, json=payload, headers=HEADERS)
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Ingested telemetry -> Status: {res.status_code}")
        except Exception as e:
            print(f"Failed to post telemetry: {e}")
        time.sleep(5)