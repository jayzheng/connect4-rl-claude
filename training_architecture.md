# Training Architecture: Minimal 6-Layer Neural Network

## Overview

This document describes the minimal neural network architecture used for the Connect 4 AI.
The network is intentionally kept small (6 core layers, ~369K parameters) so we can iterate
quickly. More layers and complexity can be added later once baseline training is validated.

## Input Representation

The 6x7 Connect 4 board is encoded as a **2-channel binary tensor** of shape `(2, 6, 7)`:

- **Channel 0**: binary mask of the current player's pieces (1 where piece exists, 0 elsewhere)
- **Channel 1**: binary mask of the opponent's pieces

This encoding lets the network learn relative positional features without needing to
know which player it is in absolute terms.

---

## The 6 Core Layers

### Layer 1: Conv2d (2 → 32 channels, 3x3 kernel, padding=1)

**Purpose**: Extract low-level spatial patterns from the raw board input.

A 3x3 convolutional kernel slides across the board and learns to detect local features
such as adjacent pieces, edge positions, and small clusters. The 32 output filters mean
the network can learn 32 different types of local patterns simultaneously. Padding=1
preserves the spatial dimensions (6x7) so no board information is lost at the edges.

**Output shape**: `(batch, 32, 6, 7)`

### Layer 2: ReLU (Rectified Linear Unit)

**Purpose**: Introduce non-linearity so the network can learn complex, non-linear patterns.

Without activation functions, stacking multiple linear layers would collapse to a single
linear transformation, making the network no more powerful than one layer. ReLU is chosen
for its simplicity, computational efficiency, and resistance to the vanishing gradient
problem. It zeroes out negative values while passing positive values unchanged.

**Output shape**: `(batch, 32, 6, 7)` (unchanged)

### Layer 3: Conv2d (32 → 64 channels, 3x3 kernel, padding=1)

**Purpose**: Build higher-level spatial features by combining the low-level patterns from Layer 1.

This second convolutional layer has a wider receptive field (effectively 5x5 when combined
with Layer 1) and can detect multi-piece patterns like two-in-a-row threats, blocking
positions, and fork setups. Doubling the channel count (32 → 64) gives the network more
capacity to represent these increasingly complex features.

**Output shape**: `(batch, 64, 6, 7)`

### Layer 4: ReLU

**Purpose**: Second non-linear activation, same rationale as Layer 2.

Enables the network to compose complex feature detectors from the output of the second
convolution. The combination of two Conv+ReLU blocks creates a feature hierarchy: low-level
patterns → mid-level patterns.

**Output shape**: `(batch, 64, 6, 7)` (unchanged)

### Layer 5: Flatten

**Purpose**: Reshape the 2D spatial feature maps into a 1D vector for the fully-connected layer.

The convolutional layers operate on 2D spatial grids, but the output heads need a flat vector.
Flatten converts the `(64, 6, 7)` tensor into a single vector of length `64 * 6 * 7 = 2688`.
This step bridges the spatial processing (CNN) and the decision-making (Linear) parts of
the network.

**Output shape**: `(batch, 2688)`

### Layer 6: Linear (2688 → 128) + ReLU

**Purpose**: Compress the spatial features into a compact representation shared by both output heads.

This fully-connected layer forces the network to distill the 2688-dimensional feature map into
a 128-dimensional "board understanding" vector. This shared representation is then used by
both the value head (how good is this position?) and the policy head (which move should I play?).
The compression encourages the network to learn only the most important features. ReLU activation
is applied after this layer to maintain non-linearity.

**Output shape**: `(batch, 128)`

---

## Output Heads

### Value Head: Linear(128 → 1) + tanh

**Purpose**: Evaluate the current board position.

Outputs a single scalar in [-1, +1]:
- **+1** = current player is winning
- **-1** = current player is losing
- **0** = roughly even position

The tanh activation naturally bounds the output to this range. This value estimate is used
by MCTS to evaluate leaf nodes without playing to the end of the game.

### Policy Head: Linear(128 → 42)

**Purpose**: Suggest which moves are most promising.

Outputs 42 raw logits (one per board cell in the 6x7 grid). These are converted to
probabilities via softmax, with illegal moves masked out. The policy is used by MCTS
to guide its search toward promising moves, dramatically reducing the search space.

---

## Parameter Count

| Component       | Parameters |
|-----------------|-----------|
| Conv1 (2→32)    | 608       |
| Conv2 (32→64)   | 18,496    |
| FC (2688→128)   | 344,192   |
| Value Head      | 129       |
| Policy Head     | 5,418     |
| **Total**       | **~369K** |

## Why This Architecture?

1. **Minimal viable network**: 6 layers is the smallest architecture that can meaningfully
   learn Connect 4 patterns. CNN layers capture spatial board patterns, while the Linear
   layer enables position evaluation.

2. **Fast iteration**: With only ~369K parameters, training is fast — allowing rapid
   experimentation with hyperparameters and training procedures.

3. **Extensible**: The architecture can be expanded by:
   - Adding more convolutional layers (deeper feature extraction)
   - Adding residual connections (preventing gradient degradation)
   - Adding batch normalization (stabilizing training)
   - Increasing channel counts or hidden sizes

4. **Proven components**: Each layer type (Conv2d, ReLU, Flatten, Linear) is a standard
   deep learning building block with well-understood behavior.
