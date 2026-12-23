
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.documents import router as documents_router

app = FastAPI(
    title="AI Document Assistant",
    description="AI-powered document question answering system",
    version="1.0.0"
)

# Connect React frontend with FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://ai-document-assistant-1-ci14.onrender.com"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    documents_router,
    prefix="/api/documents",
    tags=["Documents"]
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
