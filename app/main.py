import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.core.config import settings
from app.api.router import api_router
from app.services.prediction_service import prediction_service

# Configure logging
logging.basicConfig(
    level=settings.LOG_LEVEL,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.PROJECT_NAME,
        version="1.0.0",
        description="Fraud detection API using ML predictions."
    )

    # Allow CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Mount static files for the UI Dashboard
    app.mount("/static", StaticFiles(directory="static"), name="static")

    @app.get("/", include_in_schema=False)
    async def serve_ui():
        return FileResponse("static/index.html")

    app.include_router(api_router, prefix=settings.API_V1_STR)

    @app.on_event("startup")
    async def startup_event():
        logger.info(f"Starting {settings.PROJECT_NAME}...")
        # Since prediction_service loads the model at initialization,
        # we can verify status here
        if prediction_service.model is None:
            logger.warning("Application started, but no model artifact was found.")

    return app

app = create_app()

if __name__ == "__main__":
    import uvicorn
import utils.transport
import utils.session
    uvicorn.run("app.main:app", host=settings.HOST, port=settings.PORT, reload=True)
