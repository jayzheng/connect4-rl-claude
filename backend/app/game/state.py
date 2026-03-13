"""Immutable game state for Connect 4."""

import numpy as np
from app.config import BOARD_ROWS, BOARD_COLS, ACTION_SIZE


# Pre-compute all winning lines (indices into flat board)
def _compute_winners():
    winners = []
    for row in range(BOARD_ROWS):
        for col in range(BOARD_COLS):
            idx = row * BOARD_COLS + col
            # Horizontal
            if col + 3 < BOARD_COLS:
                winners.append([idx, idx + 1, idx + 2, idx + 3])
            # Vertical
            if row + 3 < BOARD_ROWS:
                winners.append([idx, idx + BOARD_COLS, idx + 2 * BOARD_COLS, idx + 3 * BOARD_COLS])
            # Diagonal down-right
            if row + 3 < BOARD_ROWS and col + 3 < BOARD_COLS:
                winners.append([idx, idx + BOARD_COLS + 1, idx + 2 * (BOARD_COLS + 1), idx + 3 * (BOARD_COLS + 1)])
            # Diagonal down-left
            if row + 3 < BOARD_ROWS and col - 3 >= 0:
                winners.append([idx, idx + BOARD_COLS - 1, idx + 2 * (BOARD_COLS - 1), idx + 3 * (BOARD_COLS - 1)])
    return winners


WINNERS = _compute_winners()


class GameState:
    """Immutable state of a Connect 4 game.

    Board is stored as a flat numpy array of 42 elements.
    Values: 1 (player 1), -1 (player 2), 0 (empty).
    Layout: row-major, top-to-bottom (index 0 = top-left).
    """

    def __init__(self, board: np.ndarray, player_turn: int):
        self.board = board.copy()
        self.player_turn = player_turn  # 1 or -1

    @property
    def id(self) -> str:
        return ''.join(str(int(x) + 1) for x in self.board) + str(int(self.player_turn + 1))

    @property
    def binary(self) -> np.ndarray:
        """Two-plane binary encoding: [current_player_pieces, opponent_pieces]."""
        current = (self.board == self.player_turn).astype(np.float32)
        opponent = (self.board == -self.player_turn).astype(np.float32)
        return np.concatenate([current, opponent])

    @property
    def allowed_actions(self) -> list[int]:
        """Return list of playable cell indices (gravity-based).

        A cell is playable if it's empty AND either it's in the bottom row
        or the cell below it is occupied.
        """
        actions = []
        for col in range(BOARD_COLS):
            for row in range(BOARD_ROWS - 1, -1, -1):
                idx = row * BOARD_COLS + col
                if self.board[idx] == 0:
                    actions.append(idx)
                    break
        return actions

    @property
    def allowed_columns(self) -> list[int]:
        """Return list of playable column indices."""
        cols = []
        for col in range(BOARD_COLS):
            if self.board[col] == 0:  # top row of column is empty
                cols.append(col)
        return cols

    def column_to_action(self, col: int) -> int | None:
        """Convert a column index to the cell index where the piece lands."""
        for row in range(BOARD_ROWS - 1, -1, -1):
            idx = row * BOARD_COLS + col
            if self.board[idx] == 0:
                return idx
        return None

    @property
    def is_end_game(self) -> bool:
        winner = self._check_winner()
        if winner != 0:
            return True
        return len(self.allowed_actions) == 0

    @property
    def value(self) -> tuple[float, float, float]:
        """Return (value_for_current_player, score_p1, score_p2).

        value: -1 if current player lost (previous player won),
                0 if draw, 0 if game not over.
        """
        winner = self._check_winner()
        if winner != 0:
            # Winner is whoever just played (not current player)
            return (-1.0, -1.0, 1.0)
        if len(self.allowed_actions) == 0:
            return (0.0, 0.0, 0.0)
        return (0.0, 0.0, 0.0)

    def _check_winner(self) -> int:
        """Return the winning player (1 or -1) or 0 if no winner."""
        for line in WINNERS:
            vals = self.board[line]
            if vals[0] != 0 and np.all(vals == vals[0]):
                return int(vals[0])
        return 0

    def take_action(self, action: int) -> tuple['GameState', float, bool]:
        """Apply action (cell index) and return (new_state, value, done).

        Value is from the perspective of the NEW current player.
        """
        new_board = self.board.copy()
        new_board[action] = self.player_turn
        new_state = GameState(new_board, -self.player_turn)

        done = new_state.is_end_game
        value = new_state.value[0]  # value for new current player

        return new_state, value, done

    def render(self) -> str:
        """Return a string representation of the board."""
        symbols = {1: 'X', -1: 'O', 0: '.'}
        lines = []
        for row in range(BOARD_ROWS):
            cells = []
            for col in range(BOARD_COLS):
                cells.append(symbols[int(self.board[row * BOARD_COLS + col])])
            lines.append(' '.join(cells))
        lines.append(' '.join(str(i) for i in range(BOARD_COLS)))
        return '\n'.join(lines)

    def to_dict(self) -> dict:
        """Serialize to dictionary."""
        return {
            'board': self.board.tolist(),
            'player_turn': self.player_turn,
            'allowed_columns': self.allowed_columns,
            'is_end_game': self.is_end_game,
            'winner': self._check_winner(),
        }
