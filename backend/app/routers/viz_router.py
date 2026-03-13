"""Visualization API endpoints."""

from fastapi import APIRouter, HTTPException
from app.ai.network import ResidualCNN, get_latest_model_version, load_model
from app.visualization.network_viz import (
    get_architecture_info,
    get_weight_heatmaps,
    get_weight_distribution,
)
from app.training.pipeline import get_pipeline

router = APIRouter(prefix="/api/viz", tags=["visualization"])


@router.get("/architecture")
def get_architecture():
    """Get the neural network architecture."""
    model = ResidualCNN()
    return get_architecture_info(model)


@router.get("/weights/current")
def get_current_weights():
    """Get weight data for the current best model (or untrained)."""
    latest = get_latest_model_version("best")
    if latest >= 0:
        model = load_model("best", latest)
    else:
        model = ResidualCNN()

    return {
        'version': latest,
        'heatmaps': get_weight_heatmaps(model),
        'distributions': get_weight_distribution(model),
    }


@router.get("/weights/{version}")
def get_weights(version: int):
    """Get weight heatmaps for a specific model version."""
    try:
        model = load_model("best", version)
    except FileNotFoundError:
        raise HTTPException(404, f"Model version {version} not found")
    except Exception:
        raise HTTPException(404, f"Model version {version} not found")

    return {
        'version': version,
        'heatmaps': get_weight_heatmaps(model),
        'distributions': get_weight_distribution(model),
    }


@router.get("/training-progress")
def get_training_progress():
    """Get training progress data for charts."""
    pipeline = get_pipeline()
    history = pipeline.get_history()

    iterations = []
    value_losses = []
    policy_losses = []
    total_losses = []
    promotions = []

    for record in history:
        it = record['iteration']
        iterations.append(it)

        if record.get('losses'):
            last_loss = record['losses'][-1]
            value_losses.append(last_loss['value_loss'])
            policy_losses.append(last_loss['policy_loss'])
            total_losses.append(last_loss['total_loss'])
        else:
            value_losses.append(None)
            policy_losses.append(None)
            total_losses.append(None)

        if record.get('evaluation', {}).get('promoted'):
            promotions.append(it)

    return {
        'iterations': iterations,
        'value_losses': value_losses,
        'policy_losses': policy_losses,
        'total_losses': total_losses,
        'promotions': promotions,
        'total_iterations': len(iterations),
    }
