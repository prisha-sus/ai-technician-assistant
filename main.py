from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Initialize FastAPI application
app = FastAPI(
    title="AI Technician Assistant API",
    description="Backend service for vehicle telemetry interpretation and diognostic RAG workflow.",
    version="0.1.0"
)

# Enable CORS (Allow cross-rigin requests during local development)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True, 
    allow_methods=["*"], # Allow GET, POST, OPTIONS, etc.
    allow_headers=["*"]
)

@app.get("/health", tags=["Health Check"])
def health_check():
    # Verify the backend server is up and running.
    return {"status": "ok", "message": "AI Technician Assistant API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)