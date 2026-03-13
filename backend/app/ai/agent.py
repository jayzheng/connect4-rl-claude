"""Agent combining Neural Network and MCTS for move selection."""

import numpy as np
import torch
import torch.nn.functional as F

from app.config import MCTS_SIMS, ACTION_SIZE, BOARD_ROWS, BOARD_COLS
from app.ai.network import ResidualCNN, convert_to_model_input
from app.ai.mcts import MCTS, Node, Edge


class Agent:
    """AI agent that uses a neural network and MCTS to select moves."""

    def __init__(self, model: ResidualCNN, mcts_sims: int = MCTS_SIMS):
        self.model = model
        self.mcts: MCTS | None = None
        self.mcts_sims = mcts_sims

    def build_mcts(self, state):
        """Initialize a new MCTS tree rooted at the given state."""
        self.mcts = MCTS(state)

    def change_root_mcts(self, state) -> bool:
        """Try to reuse existing MCTS tree by moving root."""
        if self.mcts is None:
            return False
        return self.mcts.change_root(state)

    def act(self, state, tau: float) -> tuple[int, np.ndarray, float, float]:
        """Select an action using MCTS.

        Args:
            state: current GameState
            tau: temperature (1=explore, 0=exploit)

        Returns:
            (action, pi, mcts_value, nn_value)
        """
        # Set up MCTS tree
        if not self.change_root_mcts(state):
            self.build_mcts(state)

        # Run simulations
        for _ in range(self.mcts_sims):
            self._simulate()

        # Get action values
        pi, values = self._get_action_values(tau)

        # Choose action
        action, value = self._choose_action(pi, values, tau)

        # Get NN's raw value estimate
        nn_value = self.get_predictions(state)[0]

        # Move root to new state
        next_state, _, _ = state.take_action(action)
        self.change_root_mcts(next_state)

        return action, pi, value, nn_value

    def _simulate(self):
        """Run one MCTS simulation: select → evaluate → backfill."""
        leaf, value, done, breadcrumbs = self.mcts.move_to_leaf()

        if not done:
            value, probs, allowed = self.get_predictions(leaf.state)
            # Expand leaf
            for action in allowed:
                new_state, _, _ = leaf.state.take_action(action)
                if new_state.id in self.mcts.tree:
                    child = self.mcts.tree[new_state.id]
                else:
                    child = Node(new_state)
                    self.mcts.add_node(child)

                edge = Edge(leaf, child, probs[action], action)
                leaf.edges.append((action, edge))

        self.mcts.back_fill(leaf, value, breadcrumbs)

    def get_predictions(self, state) -> tuple[float, np.ndarray, list[int]]:
        """Get NN predictions for a state.

        Returns (value, action_probs, allowed_actions).
        """
        self.model.eval()
        x = convert_to_model_input(state.binary)
        x = torch.FloatTensor(x).unsqueeze(0)

        with torch.no_grad():
            value, logits = self.model(x)

        value = value.item()
        logits = logits.squeeze(0)

        allowed = state.allowed_actions

        # Mask illegal actions and compute probabilities
        mask = torch.full((ACTION_SIZE,), float('-inf'))
        for a in allowed:
            mask[a] = 0.0

        masked_logits = logits + mask
        probs = F.softmax(masked_logits, dim=0).numpy()

        return value, probs, allowed

    def _get_action_values(self, tau: float) -> tuple[np.ndarray, np.ndarray]:
        """Compute pi (action probabilities) from MCTS visit counts."""
        pi = np.zeros(ACTION_SIZE, dtype=np.float32)
        values = np.zeros(ACTION_SIZE, dtype=np.float32)

        for action, edge in self.mcts.root.edges:
            pi[action] = edge.N
            values[action] = edge.Q

        if tau == 0:
            # Deterministic: pick best
            best = np.argmax(pi)
            pi = np.zeros_like(pi)
            pi[best] = 1.0
        else:
            # Temperature-based sampling
            pi = pi ** (1.0 / tau)
            total = pi.sum()
            if total > 0:
                pi /= total
            else:
                # Fallback to uniform over allowed actions
                allowed = self.mcts.root.state.allowed_actions
                for a in allowed:
                    pi[a] = 1.0 / len(allowed)

        return pi, values

    def _choose_action(self, pi: np.ndarray, values: np.ndarray, tau: float) -> tuple[int, float]:
        """Choose an action from the policy distribution."""
        if tau == 0:
            action = np.argmax(pi)
        else:
            action = np.random.choice(len(pi), p=pi)

        return int(action), float(values[action])

    def replay(self, memory_samples: list[dict]):
        """Train the model on a batch of memory samples.

        Returns (value_loss, policy_loss, total_loss).
        """
        from app.ai.network import masked_policy_loss

        self.model.train()
        optimizer = torch.optim.SGD(
            self.model.parameters(),
            lr=0.1, momentum=0.9, weight_decay=0.0001
        )

        states = np.array([convert_to_model_input(s['state']) for s in memory_samples])
        target_values = np.array([s['value'] for s in memory_samples], dtype=np.float32)
        target_policies = np.array([s['AV'] for s in memory_samples], dtype=np.float32)

        states_t = torch.FloatTensor(states)
        values_t = torch.FloatTensor(target_values).unsqueeze(1)
        policies_t = torch.FloatTensor(target_policies)

        optimizer.zero_grad()
        pred_values, pred_logits = self.model(states_t)

        value_loss = F.mse_loss(pred_values, values_t)
        policy_loss = masked_policy_loss(pred_logits, policies_t)
        total_loss = 0.5 * value_loss + 0.5 * policy_loss

        total_loss.backward()
        optimizer.step()

        return value_loss.item(), policy_loss.item(), total_loss.item()
