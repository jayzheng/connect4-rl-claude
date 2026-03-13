"""Training memory buffer for self-play data."""

from collections import deque
import numpy as np
from app.config import MEMORY_SIZE


class Memory:
    """Stores training data from self-play games.

    Short-term memory holds positions from the current game.
    Long-term memory accumulates across games for training.
    """

    def __init__(self, max_size: int = MEMORY_SIZE):
        self.stmemory: list[dict] = []
        self.ltmemory: deque = deque(maxlen=max_size)

    def commit_stmemory(self, identities_fn, state, action_values: np.ndarray):
        """Add current position to short-term memory with data augmentation."""
        for s, av in identities_fn(state, action_values):
            self.stmemory.append({
                'state': s.binary,
                'AV': av,
                'player_turn': s.player_turn,
            })

    def commit_ltmemory(self):
        """Move short-term memory to long-term memory, assigning game values."""
        for entry in self.stmemory:
            self.ltmemory.append(entry)
        self.clear_stmemory()

    def clear_stmemory(self):
        self.stmemory = []

    def assign_values(self, final_value: float, final_player_turn: int):
        """Assign outcome values to all positions in short-term memory.

        final_value: game outcome from perspective of final_player_turn
        """
        for entry in self.stmemory:
            if entry['player_turn'] == final_player_turn:
                entry['value'] = final_value
            else:
                entry['value'] = -final_value

    def sample(self, batch_size: int) -> list[dict]:
        """Sample a minibatch from long-term memory."""
        import random
        size = min(batch_size, len(self.ltmemory))
        return random.sample(list(self.ltmemory), size)

    @property
    def ltmemory_size(self) -> int:
        return len(self.ltmemory)
