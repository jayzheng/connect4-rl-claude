"""Self-play game generation for training data collection."""

import numpy as np
from app.game.engine import Game
from app.ai.agent import Agent
from app.ai.memory import Memory
from app.config import TURNS_UNTIL_TAU0


def play_match(player1: Agent, player2: Agent, game: Game,
               memory: Memory | None = None,
               turns_until_tau0: int = TURNS_UNTIL_TAU0) -> tuple[float, list[dict]]:
    """Play a single game between two agents.

    Returns:
        (result, moves_list)
        result: 1 if player1 wins, -1 if player2 wins, 0 if draw
        moves_list: list of {player, action, board_state} dicts
    """
    state = game.reset()
    done = False
    turn = 0
    value = 0
    moves = []

    players = {1: player1, -1: player2}

    # Reset MCTS trees
    player1.build_mcts(state)
    player2.build_mcts(state)

    while not done:
        tau = 1 if turn < turns_until_tau0 else 0
        current_player = players[state.player_turn]

        action, pi, _, _ = current_player.act(state, tau)

        # Store move info
        moves.append({
            'player': state.player_turn,
            'action': action,
            'column': action % game.grid_shape[1],
            'board_state': state.board.tolist(),
        })

        # Commit to memory if collecting training data
        if memory is not None:
            memory.commit_stmemory(Game.identities, state, pi)

        # Take action
        state, value, done, _ = game.step(action)
        turn += 1

        # Update other player's MCTS root
        other_player = players[state.player_turn]
        if not other_player.change_root_mcts(state):
            other_player.build_mcts(state)

    # Determine result
    if value == 0:
        result = 0  # draw
    else:
        # value is from current player's perspective, and it's -1 (they lost)
        # meaning the previous player won
        result = -state.player_turn  # winner

    # Assign values to memory
    if memory is not None:
        # The game ended with value from perspective of current player
        # Current player is the one who DIDN'T make the last move
        memory.assign_values(-value, state.player_turn)
        memory.commit_ltmemory()

    return result, moves


def play_matches(player1: Agent, player2: Agent, episodes: int,
                 memory: Memory | None = None,
                 turns_until_tau0: int = TURNS_UNTIL_TAU0) -> dict:
    """Play multiple games between two agents.

    Returns dict with scores, all moves, and per-game results.
    """
    scores = {'player1': 0, 'player2': 0, 'draws': 0}
    all_games = []

    for ep in range(episodes):
        game = Game()
        # Alternate who goes first
        if ep % 2 == 0:
            result, moves = play_match(player1, player2, game, memory, turns_until_tau0)
        else:
            result, moves = play_match(player2, player1, game, memory, turns_until_tau0)
            result = -result  # flip since players swapped

        if result == 1:
            scores['player1'] += 1
        elif result == -1:
            scores['player2'] += 1
        else:
            scores['draws'] += 1

        all_games.append({'result': result, 'moves': moves})

    return {
        'scores': scores,
        'games': all_games,
    }
