"""Improved CNN for Connect 4 (dual-head: value + policy).

Architecture: 3 Conv+BN+ReLU blocks → Flatten → Linear
Key improvements over v1 minimal architecture:
  - BatchNorm after every Conv (stabilises training, faster convergence)
  - Third conv layer (wider receptive field — can now see full-board threats)
  - Doubled FC hidden size (more representational capacity)
"""

import os
import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np

from app.config import (
    BOARD_ROWS, BOARD_COLS, ACTION_SIZE,
    CONV1_FILTERS, CONV2_FILTERS, CONV3_FILTERS, FC_HIDDEN,
    REG_CONST, LEARNING_RATE, MOMENTUM, MODELS_DIR,
)


class ResidualCNN(nn.Module):
    """Dual-head CNN for Connect 4 with 3 conv blocks + BatchNorm.

    Core layers:
        1.  Conv2d  (2 → 32, 3x3)    – extract local spatial patterns
        2.  BatchNorm2d(32)            – stabilise activations
        3.  ReLU                       – non-linearity
        4.  Conv2d  (32 → 64, 3x3)   – mid-level feature detection
        5.  BatchNorm2d(64)            – stabilise activations
        6.  ReLU                       – non-linearity
        7.  Conv2d  (64 → 64, 3x3)   – wider receptive field (sees full-board threats)
        8.  BatchNorm2d(64)            – stabilise activations
        9.  ReLU                       – non-linearity
        10. Flatten                    – reshape to 1-D vector
        11. Linear  (2688 → 256)      – feature compression
        12. ReLU                       – non-linearity

    Output heads:
        Value  : Linear(256, 1) + tanh   → position evaluation in [-1, 1]
        Policy : Linear(256, 42)          → move logits for all 42 cells
    """

    def __init__(self):
        super().__init__()

        # Block 1 — low-level patterns (adjacent pieces, edges)
        self.conv1 = nn.Conv2d(2, CONV1_FILTERS, kernel_size=3, padding=1, bias=False)
        self.bn1   = nn.BatchNorm2d(CONV1_FILTERS)

        # Block 2 — mid-level patterns (2-in-a-row threats, partial connects)
        self.conv2 = nn.Conv2d(CONV1_FILTERS, CONV2_FILTERS, kernel_size=3, padding=1, bias=False)
        self.bn2   = nn.BatchNorm2d(CONV2_FILTERS)

        # Block 3 — wider receptive field; can now see full-row/column/diagonal threats
        self.conv3 = nn.Conv2d(CONV2_FILTERS, CONV3_FILTERS, kernel_size=3, padding=1, bias=False)
        self.bn3   = nn.BatchNorm2d(CONV3_FILTERS)

        # FC — distil 2688-D spatial features to 256-D board summary
        self.fc = nn.Linear(CONV3_FILTERS * BOARD_ROWS * BOARD_COLS, FC_HIDDEN)

        # Output heads
        self.value_head  = nn.Linear(FC_HIDDEN, 1)
        self.policy_head = nn.Linear(FC_HIDDEN, ACTION_SIZE)

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        """Forward pass. Returns (value, policy_logits).

        Args:
            x: input tensor of shape (batch, 2, 6, 7)

        Returns:
            value: (batch, 1) position evaluation in [-1, 1]
            policy_logits: (batch, 42) raw move scores
        """
        out = F.relu(self.bn1(self.conv1(x)))   # Block 1
        out = F.relu(self.bn2(self.conv2(out)))  # Block 2
        out = F.relu(self.bn3(self.conv3(out)))  # Block 3
        out = out.view(out.size(0), -1)          # Flatten
        out = F.relu(self.fc(out))               # FC

        v = torch.tanh(self.value_head(out))
        p = self.policy_head(out)

        return v, p

    def predict(self, state_binary: np.ndarray) -> tuple[float, np.ndarray]:
        """Predict value and policy for a single state.

        Args:
            state_binary: flat binary array (84,) from GameState.binary

        Returns:
            (value_scalar, policy_probs_array_of_42)
        """
        self.eval()
        x = convert_to_model_input(state_binary)
        x = torch.FloatTensor(x).unsqueeze(0)

        with torch.no_grad():
            value, policy_logits = self(x)

        value = value.item()
        # Convert logits to probabilities
        policy = F.softmax(policy_logits, dim=1).squeeze(0).numpy()
        return value, policy


def convert_to_model_input(state_binary: np.ndarray) -> np.ndarray:
    """Convert flat binary (84,) to (2, 6, 7) tensor input."""
    return state_binary.reshape(2, BOARD_ROWS, BOARD_COLS)


def masked_policy_loss(logits: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
    """Cross-entropy loss with masking for illegal actions.

    Positions where target is 0 get their logits set to -100.
    """
    mask = targets == 0
    masked_logits = logits.clone()
    masked_logits[mask] = -100.0
    log_probs = F.log_softmax(masked_logits, dim=1)
    loss = -torch.sum(targets * log_probs, dim=1).mean()
    return loss


def save_model(model: ResidualCNN, name: str, version: int):
    """Save model checkpoint."""
    os.makedirs(MODELS_DIR, exist_ok=True)
    path = os.path.join(MODELS_DIR, f"{name}_v{version}.pt")
    torch.save(model.state_dict(), path)
    return path


def load_model(name: str, version: int) -> ResidualCNN:
    """Load model checkpoint."""
    model = ResidualCNN()
    path = os.path.join(MODELS_DIR, f"{name}_v{version}.pt")
    model.load_state_dict(torch.load(path, weights_only=True))
    return model


def get_latest_model_version(name: str = "best") -> int:
    """Find the highest version number for a model name."""
    if not os.path.exists(MODELS_DIR):
        return -1
    versions = []
    prefix = f"{name}_v"
    for f in os.listdir(MODELS_DIR):
        if f.startswith(prefix) and f.endswith(".pt"):
            try:
                v = int(f[len(prefix):-3])
                versions.append(v)
            except ValueError:
                pass
    return max(versions) if versions else -1
