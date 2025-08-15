from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import upload, categorize, transactions, categories, analytics, auth
import os

app = FastAPI(
    title="Finance Tracker API",
    description="AI-powered personal finance tracker with multi-database architecture",
    version="1.0.0"
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # Next.js default port
        "http://localhost:3001",  # Alternative Next.js port
        "http://localhost:3002",  # Alternative Next.js port
        "http://localhost:3003",  # Current frontend port
        "http://localhost:3004",  # Alternative Next.js port
        "http://localhost:3005",  # Alternative Next.js port
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from app.config.database import init_databases

# Initialize databases on startup
@app.on_event("startup")
async def startup_event():
    await init_databases()

# Include routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["authentication"])
app.include_router(upload.router, prefix="/api/v1/upload", tags=["upload"])
app.include_router(categorize.router, prefix="/api/v1/categorize", tags=["categorize"])
app.include_router(transactions.router, prefix="/api/v1/transactions", tags=["transactions"])
app.include_router(categories.router, prefix="/api/v1/categories", tags=["categories"])  
app.include_router(analytics.router, prefix="/api/v1/analytics", tags=["analytics"])

@app.get("/")
async def root():
    return {
        "message": "Finance Tracker API",
        "version": "1.0.0",
        "databases": {
            "mongodb": "Connected" if os.getenv("MONGODB_URL") else "Not configured",
            "neo4j": "Connected" if os.getenv("NEO4J_URL") else "Not configured",
            "snowflake": "Connected" if os.getenv("SNOWFLAKE_ACCOUNT") else "Not configured"
        }
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}