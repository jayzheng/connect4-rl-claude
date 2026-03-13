"""Step definitions for game rules BDD tests."""

import numpy as np
import pytest
from pytest_bdd import scenarios, given, when, then, parsers

from app.game.engine import Game
from app.game.state import GameState
from app.config import BOARD_ROWS, BOARD_COLS

scenarios('../features/game_rules.feature')


@pytest.fixture
def game_context():
    return {}


@given("a new game")
def new_game(game_context):
    game = Game()
    state = game.reset()
    game_context['game'] = game
    game_context['state'] = state


@then("the board should be empty")
def board_empty(game_context):
    state = game_context['state']
    assert np.all(state.board == 0)


@then("it should be player 1's turn")
def player1_turn(game_context):
    state = game_context['state']
    assert state.player_turn == 1


@then("all 7 columns should be available")
def all_columns_available(game_context):
    state = game_context['state']
    assert state.allowed_columns == list(range(7))


@when("player 1 drops a piece in column 3")
def player1_drops_col3(game_context):
    state = game_context['state']
    action = state.column_to_action(3)
    new_state, _, _ = state.take_action(action)
    game_context['state'] = new_state


@then("the piece should land in the bottom row of column 3")
def piece_bottom_row_col3(game_context):
    # After player 1 played, board has changed. Check previous state's action.
    # The piece for player 1 is at bottom row, col 3
    state = game_context['state']
    bottom_idx = (BOARD_ROWS - 1) * BOARD_COLS + 3
    assert state.board[bottom_idx] == 1


@then("it should be player 2's turn")
def player2_turn(game_context):
    state = game_context['state']
    assert state.player_turn == -1


@when("player 2 drops a piece in column 3")
def player2_drops_col3(game_context):
    state = game_context['state']
    action = state.column_to_action(3)
    new_state, _, _ = state.take_action(action)
    game_context['state'] = new_state


@then("there should be 2 pieces in column 3")
def two_pieces_col3(game_context):
    state = game_context['state']
    count = 0
    for row in range(BOARD_ROWS):
        if state.board[row * BOARD_COLS + 3] != 0:
            count += 1
    assert count == 2


@then("the bottom piece should be player 1's")
def bottom_piece_player1(game_context):
    state = game_context['state']
    bottom_idx = (BOARD_ROWS - 1) * BOARD_COLS + 3
    assert state.board[bottom_idx] == 1


@when("column 0 is filled with 6 pieces")
def fill_column_0(game_context):
    state = game_context['state']
    for _ in range(6):
        action = state.column_to_action(0)
        # Both players place in col 0 (alternating 1/-1), filling it without triggering a win
        state, _, done = state.take_action(action)
        if done:
            break
    game_context['state'] = state


@then("column 0 should not be in allowed columns")
def col0_not_allowed(game_context):
    state = game_context['state']
    assert 0 not in state.allowed_columns


@when("player 1 plays columns 0, 1, 2, 3 on the bottom row")
def player1_horizontal_win(game_context):
    """Player 1 places in cols 0,1,2,3 and player 2 in cols 0,1,2 (row above)."""
    state = game_context['state']
    # P1: col0, P2: col4, P1: col1, P2: col5, P1: col2, P2: col6, P1: col3 -> win
    moves = [(0, 4), (1, 5), (2, 6)]
    for p1_col, p2_col in moves:
        action = state.column_to_action(p1_col)
        state, _, done = state.take_action(action)
        if done:
            break
        action = state.column_to_action(p2_col)
        state, _, done = state.take_action(action)
        if done:
            break
    if not done:
        action = state.column_to_action(3)
        state, _, done = state.take_action(action)
    game_context['state'] = state


@then("the game should be over")
def game_over(game_context):
    state = game_context['state']
    assert state.is_end_game


@then("player 1 should be the winner")
def player1_wins(game_context):
    state = game_context['state']
    assert state._check_winner() == 1


@when("player 1 stacks 4 pieces in column 0")
def player1_vertical_win(game_context):
    """Player 1 stacks 4 in column 0, player 2 plays elsewhere."""
    state = game_context['state']
    for i in range(3):
        action = state.column_to_action(0)
        state, _, done = state.take_action(action)
        if done:
            break
        action = state.column_to_action(1)
        state, _, done = state.take_action(action)
        if done:
            break
    if not done:
        action = state.column_to_action(0)
        state, _, done = state.take_action(action)
    game_context['state'] = state


@when("player 1 has a diagonal win from bottom-left to top-right")
def player1_diagonal_win(game_context):
    """Set up a board with a diagonal win for player 1 directly."""
    board = np.zeros(BOARD_ROWS * BOARD_COLS, dtype=np.float32)
    # Player 1 diagonal: (5,0), (4,1), (3,2), (2,3)
    board[5 * BOARD_COLS + 0] = 1
    board[4 * BOARD_COLS + 1] = 1
    board[3 * BOARD_COLS + 2] = 1
    board[2 * BOARD_COLS + 3] = 1
    # Support pieces for gravity
    board[5 * BOARD_COLS + 1] = -1
    board[5 * BOARD_COLS + 2] = -1
    board[4 * BOARD_COLS + 2] = -1
    board[5 * BOARD_COLS + 3] = -1
    board[4 * BOARD_COLS + 3] = -1
    board[3 * BOARD_COLS + 3] = -1
    state = GameState(board, -1)  # It's now player 2's turn (player 1 just won)
    game_context['state'] = state


@given("a board that is completely full with no winner")
def full_board_no_winner(game_context):
    """Create a full board with no winner (draw)."""
    board = np.zeros(BOARD_ROWS * BOARD_COLS, dtype=np.float32)
    # Verified draw pattern - no 4-in-a-row in any direction
    pattern = [
        [ 1, -1,  1, -1,  1, -1,  1],
        [ 1, -1,  1, -1,  1, -1,  1],
        [-1,  1, -1,  1, -1,  1, -1],
        [-1,  1, -1,  1, -1,  1, -1],
        [ 1, -1,  1, -1,  1, -1,  1],
        [ 1, -1,  1, -1,  1, -1,  1],
    ]
    for r in range(BOARD_ROWS):
        for c in range(BOARD_COLS):
            board[r * BOARD_COLS + c] = pattern[r][c]
    state = GameState(board, 1)
    game_context['state'] = state


@then("there should be no winner")
def no_winner(game_context):
    state = game_context['state']
    assert state._check_winner() == 0
