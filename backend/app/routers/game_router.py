"""Game management API endpoints."""

import json
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

import numpy as np
from app.database import get_db
from app.models.game_record import GameRecord, MoveRecord
from app.game.engine import Game
from app.game.state import GameState
from app.config import BOARD_ROWS, BOARD_COLS

router = APIRouter(prefix="/api/game", tags=["game"])

# In-memory active games (keyed by game ID)
_active_games: dict[str, dict] = {}


class NewGameRequest(BaseModel):
    mode: str = "human_vs_human"  # "human_vs_human" or "human_vs_ai"


class MoveRequest(BaseModel):
    column: int  # 0-6


class GameStateResponse(BaseModel):
    id: str
    board: list[list[int]]
    current_player: int
    allowed_columns: list[int]
    is_end_game: bool
    winner: int
    mode: str
    status: str
    move_count: int


@router.post("/new")
def create_game(req: NewGameRequest, db: Session = Depends(get_db)):
    """Create a new game."""
    if req.mode not in ("human_vs_human", "human_vs_ai"):
        raise HTTPException(400, "Mode must be 'human_vs_human' or 'human_vs_ai'")

    record = GameRecord(mode=req.mode)
    db.add(record)
    db.commit()
    db.refresh(record)

    # Initialize in-memory game state
    game = Game()
    state = game.reset()
    _active_games[record.id] = {
        'game': game,
        'state': state,
        'move_count': 0,
    }

    return _state_response(record.id, state, req.mode, "in_progress", 0)


@router.get("/{game_id}")
def get_game(game_id: str, db: Session = Depends(get_db)):
    """Get current game state."""
    record = db.query(GameRecord).filter(GameRecord.id == game_id).first()
    if not record:
        raise HTTPException(404, "Game not found")

    if game_id in _active_games:
        g = _active_games[game_id]
        return _state_response(game_id, g['state'], record.mode, record.status, g['move_count'])

    # Rebuild from moves
    game = Game()
    state = game.reset()
    moves = db.query(MoveRecord).filter(MoveRecord.game_id == game_id).order_by(MoveRecord.move_number).all()
    for move in moves:
        action = state.column_to_action(move.column)
        if action is not None:
            state, _, _ = state.take_action(action)

    return _state_response(game_id, state, record.mode, record.status, len(moves))


@router.post("/{game_id}/move")
def make_move(game_id: str, req: MoveRequest, db: Session = Depends(get_db)):
    """Make a move in the game."""
    record = db.query(GameRecord).filter(GameRecord.id == game_id).first()
    if not record:
        raise HTTPException(404, "Game not found")
    if record.status != "in_progress":
        raise HTTPException(400, "Game is already finished")

    if game_id not in _active_games:
        raise HTTPException(400, "Game session expired. Please start a new game.")

    g = _active_games[game_id]
    state: GameState = g['state']

    if req.column < 0 or req.column >= BOARD_COLS:
        raise HTTPException(400, f"Column must be between 0 and {BOARD_COLS - 1}")

    if req.column not in state.allowed_columns:
        raise HTTPException(400, f"Column {req.column} is full")

    action = state.column_to_action(req.column)
    if action is None:
        raise HTTPException(400, "Invalid move")

    # Record the move
    player_num = 1 if state.player_turn == 1 else 2
    move_record = MoveRecord(
        game_id=game_id,
        move_number=g['move_count'] + 1,
        player=player_num,
        column=req.column,
        board_state=json.dumps(state.board.tolist()),
    )
    db.add(move_record)

    # Apply move
    new_state, value, done = state.take_action(action)
    g['state'] = new_state
    g['move_count'] += 1

    if done:
        if value == -1:  # current player (new) lost → previous player won
            winner = player_num
            record.status = "completed"
            record.winner = winner
        else:
            record.status = "draw"
            record.winner = None
        record.completed_at = datetime.utcnow()
        del _active_games[game_id]

    db.commit()

    return _state_response(
        game_id, new_state, record.mode,
        record.status, g['move_count'] if game_id in _active_games else g['move_count'],
    )


@router.get("/history/list")
def list_games(skip: int = 0, limit: int = 20, db: Session = Depends(get_db)):
    """List completed games."""
    games = (
        db.query(GameRecord)
        .filter(GameRecord.status != "in_progress")
        .order_by(GameRecord.completed_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return [{
        'id': g.id,
        'mode': g.mode,
        'status': g.status,
        'winner': g.winner,
        'created_at': g.created_at.isoformat() if g.created_at else None,
        'completed_at': g.completed_at.isoformat() if g.completed_at else None,
        'move_count': len(g.moves),
    } for g in games]


@router.get("/{game_id}/replay")
def get_replay(game_id: str, db: Session = Depends(get_db)):
    """Get all moves for replay."""
    record = db.query(GameRecord).filter(GameRecord.id == game_id).first()
    if not record:
        raise HTTPException(404, "Game not found")

    moves = (
        db.query(MoveRecord)
        .filter(MoveRecord.game_id == game_id)
        .order_by(MoveRecord.move_number)
        .all()
    )

    return {
        'game': {
            'id': record.id,
            'mode': record.mode,
            'status': record.status,
            'winner': record.winner,
        },
        'moves': [{
            'move_number': m.move_number,
            'player': m.player,
            'column': m.column,
            'board_state': json.loads(m.board_state),
        } for m in moves],
    }


def _state_response(game_id, state: GameState, mode, status, move_count) -> dict:
    board_2d = state.board.reshape(BOARD_ROWS, BOARD_COLS).tolist()
    current_player = 1 if state.player_turn == 1 else 2
    winner = state._check_winner()
    winner_num = 0
    if winner == 1:
        winner_num = 1
    elif winner == -1:
        winner_num = 2
    return {
        'id': game_id,
        'board': board_2d,
        'current_player': current_player,
        'allowed_columns': state.allowed_columns,
        'is_end_game': state.is_end_game,
        'winner': winner_num,
        'mode': mode,
        'status': status,
        'move_count': move_count,
    }
