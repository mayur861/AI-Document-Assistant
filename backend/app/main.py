    
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.documents import router as documents_router

app = FastAPI(
    title="AI Document Assistant",
    description="AI-powered document question answering system",
    version="1.0.0"
)
app.include_router(documents_router, prefix="/api/documents", tags=["Documents"])

# Connect React frontend with FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "message": "Welcome to AI Document Assistant",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "AI Document Assistant",
        "backend": "running"
    }
