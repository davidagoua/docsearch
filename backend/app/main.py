from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from app.routers import upload, search, pages
from app.rabbitmq import rabbitmq_producer
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

app = FastAPI(
    title="DocSearch API",
    description="PDF Document Search System",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Include routers
app.include_router(pages.router)
app.include_router(upload.router)
app.include_router(search.router)


@app.on_event("startup")
async def startup_event():
    """Initialize connections on startup"""
    try:
        rabbitmq_producer.connect()
    except Exception as e:
        logging.error(f"Failed to connect to RabbitMQ on startup: {e}")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    rabbitmq_producer.close()


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}
