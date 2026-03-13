"""AI move endpoint."""

import numpy as np
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.game.state import GameState
from app.ai.network import ResidualCNN, get_latest_model_version, load_model
from app.ai.agent import Agent
from app.config import BOARD_ROWS, BOARD_COLS, MCTS_SIMS

router = APIRouter(prefix="/api/ai", tags=["ai"])

# Cache the current best model
_cached_agent: Agent | None = None
_cached_version: int = -2


class AIMoveRequest(BaseModel):
    board: list[list[float]]  # 6x7 board (1, -1, 0)
    player_turn: int  # 1 or -1


class AIMoveResponse(BaseModel):
    column: int
    action: int
    value: float
    policy: list[float]


@router.post("/move", response_model=AIMoveResponse)
def get_ai_move(req: AIMoveRequest):
    """Get the AI's best move for the given board state."""
    global _cached_agent, _cached_version

    # Validate board
    if len(req.board) != BOARD_ROWS or any(len(row) != BOARD_COLS for row in req.board):
        raise HTTPException(400, f"Board must be {BOARD_ROWS}x{BOARD_COLS}")

    # Convert to GameState
    board = np.array(req.board, dtype=np.float32).flatten()
    state = GameState(board, req.player_turn)

    if state.is_end_game:
        raise HTTPException(400, "Game is already over")

    if len(state.allowed_actions) == 0:
        raise HTTPException(400, "No valid moves available")

    # Get or create agent
    agent = _get_agent()

    # Get move (tau=0 for deterministic play)
    action, pi, value, nn_value = agent.act(state, tau=0)
    column = action % BOARD_COLS

    return AIMoveResponse(
        column=column,
        action=action,
        value=nn_value,
        policy=pi.tolist(),
    )


@router.get("/models")
def list_models():
    """List available model versions."""
    from app.ai.network import MODELS_DIR
    import os

    models = []
    if os.path.exists(MODELS_DIR):
        for f in sorted(os.listdir(MODELS_DIR)):
            if f.endswith('.pt'):
                models.append({
                    'filename': f,
                    'path': os.path.join(MODELS_DIR, f),
                })

    latest = get_latest_model_version("best")
    return {
        'models': models,
        'latest_version': latest,
    }


def _get_agent() -> Agent:
    """Get the best available agent, or create an untrained one."""
    global _cached_agent, _cached_version

    latest = get_latest_model_version("best")

    if latest != _cached_version or _cached_agent is None:
        if latest >= 0:
            model = load_model("best", latest)
        else:
            # No trained model yet - use untrained (random) model
            model = ResidualCNN()
        _cached_agent = Agent(model, mcts_sims=MCTS_SIMS)
        _cached_version = latest

    return _cached_agent
