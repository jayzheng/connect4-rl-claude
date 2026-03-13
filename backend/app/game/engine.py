"""Connect 4 game engine - environment wrapper."""

import numpy as np
from app.config import BOARD_ROWS, BOARD_COLS, ACTION_SIZE
from app.game.state import GameState


class Game:
    """Connect 4 game environment, gym-like interface."""

    name = "connect4"
    grid_shape = (BOARD_ROWS, BOARD_COLS)
    input_shape = (2, BOARD_ROWS, BOARD_COLS)
    action_size = ACTION_SIZE  # 42 (flat board positions for NN)
    state_size = BOARD_ROWS * BOARD_COLS

    def __init__(self):
        self.game_state: GameState | None = None
        self.current_player: int = 1
        self.turn: int = 0

    def reset(self) -> GameState:
        """Reset and return initial state."""
        board = np.zeros(self.state_size, dtype=np.float32)
        self.game_state = GameState(board, 1)
        self.current_player = 1
        self.turn = 0
        return self.game_state

    def step(self, action: int) -> tuple[GameState, float, bool, dict]:
        """Take action, return (next_state, value, done, info)."""
        next_state, value, done = self.game_state.take_action(action)
        self.game_state = next_state
        self.current_player = next_state.player_turn
        self.turn += 1
        info = {'turn': self.turn}
        return next_state, value, done, info

    @staticmethod
    def identities(state: GameState, action_values: np.ndarray) -> list[tuple[GameState, np.ndarray]]:
        """Return symmetrically equivalent (state, action_values) pairs.

        For Connect 4: the horizontal mirror is a valid identity.
        """
        identities = [(state, action_values)]

        # Horizontal flip
        flipped_board = state.board.reshape(BOARD_ROWS, BOARD_COLS)[:, ::-1].flatten()
        flipped_state = GameState(flipped_board, state.player_turn)

        flipped_av = action_values.reshape(BOARD_ROWS, BOARD_COLS)[:, ::-1].flatten()
        identities.append((flipped_state, flipped_av))

        return identities
