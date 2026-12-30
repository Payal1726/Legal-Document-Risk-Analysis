import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import connect_to_mongo, close_mongo_connection
from app.routers import document_router, analysis_router, web_analysis_router, report_router, auth_router

# Configure logging
logging.basicConfig(
    level=logging.INFO if settings.DEBUG else logging.WARNING,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("legal_risk.main")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Connect to MongoDB
    logger.info("Initializing Legal Document Risk Analysis API...")
    await connect_to_mongo()
    yield
    # Shutdown: Close DB
    logger.info("Shutting down API...")
    await close_mongo_connection()

app = FastAPI(
    title="Legal Document Risk Analysis API",
    description="Shared NLP API for Legal and Employment Document Risk Analysis with Multiplatform Delivery",
    version="1.0.0",
    lifespan=lifespan
)

# CORS Configuration for React Frontend & Chrome Extension
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows web app and chrome extension requests
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register Routers
app.include_router(auth_router.router)
app.include_router(document_router.router)
app.include_router(analysis_router.router)
app.include_router(web_analysis_router.router)
app.include_router(report_router.router)

@app.get("/")
async def root():
    return {
        "system": "Legal Document Risk Analysis Engine",
        "status": "operational",
        "version": "1.0.0",
        "endpoints": {
            "docs": "/docs",
            "upload": "/api/documents/upload",
            "raw_text": "/api/documents/raw",
            "analysis": "/api/analysis",
            "web_extension": "/api/web/analyze",
            "reports": "/api/reports/{id}/pdf"
        }
    }

@app.get("/api/health")
async def health_check():
    from app.database import get_database
    from app.services.document_parser import DocumentParser
    db_status = "connected" if get_database() is not None else "fallback_mode"
    return {
        "status": "healthy",
        "database": db_status,
        "ocr_available": DocumentParser.is_ocr_available(),
        "llm_enhancement_enabled": settings.USE_LLM_ENHANCEMENT
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=settings.HOST, port=settings.PORT, reload=settings.DEBUG)

