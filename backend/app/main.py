from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi import status
import logging
from app.utils.logger import setup_logging, get_logger
from app.services.engine_service import EngineService

# Setup logging
setup_logging()
logger = get_logger(__name__)

app = FastAPI(
    title="Price Labyrinth",
    version="1.0.0",
    description="Pricing, optimization, and decision engine for pricing rules, elasticity, scenario simulation, and revenue-focused policy design."
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Override Pydantic / FastAPI 422 → 400 for all validation errors
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    detail = "; ".join([e["msg"] for e in exc.errors()])
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": detail},
    )

# Include routers
from app.routes import rules, scenarios, elasticity, comparison, governance

app.include_router(rules.router, prefix="/api/rules", tags=["rules"])
app.include_router(scenarios.router, prefix="/api/scenarios", tags=["scenarios"])
app.include_router(elasticity.router, prefix="/api/elasticity", tags=["elasticity"])
app.include_router(comparison.router, prefix="/api/comparisons", tags=["comparisons"])
app.include_router(governance.router, prefix="/api/audit", tags=["governance"])

# Initialize engine service on startup
engine_service = EngineService()

@app.on_event("startup")
async def startup_event():
    logger.info("Starting Price Labyrinth backend")
    await engine_service.initialize()

@app.get("/")
async def root():
    return {
        "service": "price-labyrinth",
        "status": "running",
        "version": "1.0.0"
    }

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.get("/health/ready")
async def readiness():
    # Check if engine service is ready
    return {"status": "ready" if engine_service.is_ready() else "not ready"}

@app.get("/health/live")
async def liveness():
    return {"status": "alive"}