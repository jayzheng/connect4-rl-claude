"""Training management API endpoints."""

from fastapi import APIRouter
from app.training.pipeline import get_pipeline

router = APIRouter(prefix="/api/training", tags=["training"])


@router.post("/start")
def start_training():
    """Start the training pipeline."""
    pipeline = get_pipeline()
    started = pipeline.start()
    if not started:
        return {"message": "Training is already running", "status": pipeline.get_status()}
    return {"message": "Training started", "status": pipeline.get_status()}


@router.post("/stop")
def stop_training():
    """Stop the training pipeline."""
    pipeline = get_pipeline()
    pipeline.stop()
    return {"message": "Stop signal sent", "status": pipeline.get_status()}


@router.get("/status")
def get_status():
    """Get current training status."""
    pipeline = get_pipeline()
    return pipeline.get_status()


@router.get("/history")
def get_history():
    """Get training iteration history."""
    pipeline = get_pipeline()
    return pipeline.get_history()
