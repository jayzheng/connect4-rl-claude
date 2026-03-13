"""Monte Carlo Tree Search with PUCT selection (AlphaZero-style)."""

import math
import numpy as np
from app.config import CPUCT, EPSILON, ALPHA


class Edge:
    """Edge connecting two MCTS nodes."""

    def __init__(self, in_node: 'Node', out_node: 'Node', prior: float, action: int):
        self.in_node = in_node
        self.out_node = out_node
        self.action = action
        self.player_turn = in_node.state.player_turn

        self.N: int = 0      # visit count
        self.W: float = 0.0  # total value
        self.Q: float = 0.0  # mean value
        self.P: float = prior  # prior probability from NN


class Node:
    """MCTS tree node wrapping a GameState."""

    def __init__(self, state):
        self.state = state
        self.edges: list[tuple[int, Edge]] = []

    @property
    def is_leaf(self) -> bool:
        return len(self.edges) == 0


class MCTS:
    """Monte Carlo Tree Search with PUCT and transposition table."""

    def __init__(self, root_state, cpuct: float = CPUCT):
        self.root = Node(root_state)
        self.tree: dict[str, Node] = {root_state.id: self.root}
        self.cpuct = cpuct

    def move_to_leaf(self) -> tuple[Node, float, bool, list[Edge]]:
        """Select a path from root to a leaf using PUCT.

        Returns (leaf_node, value, done, breadcrumbs).
        """
        node = self.root
        breadcrumbs = []
        done = False
        value = 0.0

        while not node.is_leaf:
            total_N = sum(edge.N for _, edge in node.edges)

            # Add Dirichlet noise at root
            if node == self.root:
                noise = np.random.dirichlet([ALPHA] * len(node.edges))
            else:
                noise = np.zeros(len(node.edges))

            best_score = -float('inf')
            best_edge = None

            for i, (action, edge) in enumerate(node.edges):
                if node == self.root:
                    prior = (1 - EPSILON) * edge.P + EPSILON * noise[i]
                else:
                    prior = edge.P

                u = self.cpuct * prior * math.sqrt(total_N) / (1 + edge.N)
                score = edge.Q + u

                if score > best_score:
                    best_score = score
                    best_edge = edge

            # Move to the child
            new_state, value, done = best_edge.in_node.state.take_action(best_edge.action)

            if new_state.id in self.tree:
                node = self.tree[new_state.id]
            else:
                node = Node(new_state)
                self.tree[new_state.id] = node
                # Update edge's out_node
                best_edge.out_node = node

            breadcrumbs.append(best_edge)

            if done:
                break

        return node, value, done, breadcrumbs

    def back_fill(self, leaf: Node, value: float, breadcrumbs: list[Edge]):
        """Backpropagate value through the path."""
        current_player = leaf.state.player_turn

        for edge in breadcrumbs:
            # Flip value based on perspective
            direction = 1 if edge.player_turn == current_player else -1
            edge.N += 1
            edge.W += value * direction
            edge.Q = edge.W / edge.N

    def add_node(self, node: Node):
        """Add node to transposition table."""
        self.tree[node.state.id] = node

    def change_root(self, state) -> bool:
        """Move root to a new state if it exists in the tree."""
        if state.id in self.tree:
            self.root = self.tree[state.id]
            return True
        return False
