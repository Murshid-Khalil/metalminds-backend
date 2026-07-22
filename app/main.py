"""
MetalMinds Unified API
Main FastAPI application integrating all 4 modules
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import module1, module2, module3, module4

app = FastAPI(
    title="MetalMinds API",
    description="Intelligent Metallurgical Analytics Platform - Unified API for all modules",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS Configuration for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Update with specific origins in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include module routers
app.include_router(module1.router, prefix="/api/v1/module1", tags=["Module 1: Predictive Maintenance"])
app.include_router(module2.router, prefix="/api/v1/module2", tags=["Module 2: Alloy Analytics"])
app.include_router(module3.router, prefix="/api/v1/module3", tags=["Module 3: Failure Analytics"])
app.include_router(module4.router, prefix="/api/v1/module4", tags=["Module 4: Anomaly Detection"])

@app.get("/")
def root():
    return {
        "message": "Welcome to MetalMinds API",
        "version": "2.0.0",
        "modules": {
            "module1": {
                "name": "Predictive Maintenance & Microstructure Analysis",
                "status": "active",
                "endpoints": "/api/v1/module1"
            },
            "module2": {
                "name": "Alloy Composition & Manufacturing Analytics",
                "status": "active",
                "endpoints": "/api/v1/module2"
            },
            "module3": {
                "name": "Destructive Testing & Failure Analytics",
                "status": "active",
                "endpoints": "/api/v1/module3"
            },
            "module4": {
                "name": "Real-time Anomaly Detection",
                "status": "coming_soon",
                "endpoints": "/api/v1/module4"
            }
        },
        "docs": "/docs",
        "health": "/health"
    }

@app.get("/health")
def health_check():
    """Health check endpoint for monitoring"""
    return {
        "status": "healthy",
        "modules": {
            "module1": "operational",
            "module2": "operational",
            "module3": "operational",
            "module4": "not_implemented"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
