# Reinforcement Learning Architecture & Training Plan

## Overview

This project uses an **AlphaZero-style** reinforcement learning approach to train a Connect 4 AI.
The system learns entirely through self-play — no human game data is needed. The key insight
from AlphaZero is combining a neural network with Monte Carlo Tree Search (MCTS) to create
a powerful learning loop.

---

## Core Components

### 1. Dual-Head Neural Network

The network serves two functions simultaneously:

- **Value Network (V)**: Estimates how good the current board position is for the
  current player. Returns a scalar in [-1, +1].
- **Policy Network (P)**: Suggests which moves are most promising. Returns a probability
  distribution over all possible moves.

Both heads share the same convolutional backbone (6-layer minimal architecture), which
means learning to evaluate positions also improves move selection, and vice versa.

**Why dual-head?** A shared backbone is more parameter-efficient and leads to better
generalization. Features useful for evaluation (e.g., detecting threats) are also useful
for move selection.

### 2. Monte Carlo Tree Search (MCTS)

MCTS is a search algorithm that explores possible future game states. It uses the neural
network to guide its search:

- **Selection**: Starting from the current position, traverse the tree using the PUCT
  formula (Polynomial Upper Confidence Trees) which balances exploration vs exploitation.
- **Expansion**: When reaching a new position, use the policy network to initialize
  the prior probabilities of each child move.
- **Evaluation**: Use the value network to estimate the leaf position's value (instead
  of playing random games to the end, as in classical MCTS).
- **Backpropagation**: Update visit counts and value estimates along the path back to
  the root.

**PUCT Formula**:
```
UCB(s, a) = Q(s, a) + c_puct * P(s, a) * sqrt(N(s)) / (1 + N(s, a))
```
Where:
- `Q(s, a)` = average value from visiting this action
- `P(s, a)` = neural network's prior probability for this action
- `N(s)` = total visits to parent
- `N(s, a)` = visits to this specific action
- `c_puct` = exploration constant (1.0)

**Configuration**:
- 50 MCTS simulations per move during self-play
- Dirichlet noise (alpha=0.8, epsilon=0.2) added to root prior for exploration

### 3. Replay Buffer (Memory)

The replay buffer stores training examples generated from self-play games:

Each memory entry contains:
- **state**: The board position (binary encoding)
- **AV (Action Values)**: The MCTS visit-count policy (improved targets from search)
- **value**: The game outcome from this position (+1 win, -1 loss, 0 draw)

**Configuration**:
- Maximum size: 30,000 entries
- Implemented as a deque (oldest entries are discarded when full)
- Samples are drawn randomly for training (breaking temporal correlations)

**Why a replay buffer?** Self-play games are correlated (consecutive positions from the
same game). Random sampling from a large buffer breaks these correlations and provides
a more diverse training signal, similar to experience replay in DQN.

---

## Training Loop (AlphaZero Pipeline)

Each training iteration consists of three phases:

### Phase 1: Self-Play (Data Generation)

```
for each episode (30 games per iteration):
    1. Initialize a new game
    2. While game is not over:
        a. Run MCTS (50 simulations) from current position
        b. Select move using MCTS visit counts as policy
           - Temperature τ=1 for first 10 moves (exploration)
           - Temperature τ→0 after move 10 (exploitation)
        c. Store (state, MCTS_policy, player) in short-term memory
    3. Assign final values based on game outcome:
        - Winner's positions get +1
        - Loser's positions get -1
        - Draw positions get 0
    4. Add all positions to long-term replay buffer
```

**Temperature schedule**: Early moves use τ=1 to encourage diverse openings. Later moves
use τ→0 (pick the best move) to generate higher-quality late-game data.

**Alternating first player**: Half the games start as player 1, half as player 2, ensuring
the agent learns both perspectives equally.

### Phase 2: Training (Network Update)

```
for each training loop (10 iterations):
    1. Sample a random mini-batch (64 examples) from replay buffer
    2. Forward pass through the network
    3. Compute dual loss:
        - Value loss: MSE between predicted value and game outcome
        - Policy loss: Cross-entropy between predicted policy and MCTS policy
        - Total loss = 0.5 * value_loss + 0.5 * policy_loss
    4. Backpropagate and update weights (SGD with momentum)
```

**Loss function details**:
- **Value loss (MSE)**: Teaches the network to accurately evaluate positions.
  `L_v = (v_predicted - v_actual)^2`
- **Policy loss (Cross-entropy)**: Teaches the network to match the MCTS-improved policy.
  `L_p = -sum(π_MCTS * log(π_network))` with illegal moves masked out.
- **Equal weighting (0.5/0.5)**: Both heads are equally important. The value head needs
  accurate evaluation for MCTS, and the policy head needs good priors to guide search.

**Optimizer**: SGD with momentum (0.9) and L2 weight decay (0.0001)
- Learning rate: 0.01 (lowered from 0.1 for the smaller network)
- Weight decay provides regularization to prevent overfitting

### Phase 3: Evaluation (Model Selection)

```
1. Run a tournament: current model vs. best model (20 games)
2. If current_wins > 1.3 * best_wins:
    - Promote: current becomes the new best model
    - Save checkpoint
3. Else:
    - Reject: reset current model to best model weights
    - Continue training
```

**Why a promotion threshold of 1.3?** This prevents spurious promotions from noise.
The current model must convincingly outperform the best model (win 30% more games)
to be accepted. This ensures monotonic improvement.

---

## Training Plan

### Stage 1: Baseline Training (Current)

**Goal**: Validate that the minimal 6-layer network can learn basic Connect 4 strategy.

**Configuration**:
| Parameter | Value | Rationale |
|-----------|-------|-----------|
| Network | 6 layers, ~369K params | Minimal viable architecture |
| MCTS sims | 50 | Enough for basic search |
| Self-play games | 30 per iteration | Moderate data generation |
| Batch size | 64 | Small batches for faster updates |
| Learning rate | 0.01 | Conservative for stable training |
| Training loops | 10 per iteration | Enough passes over data |
| Replay buffer | 30,000 | Stores ~700+ games of data |
| Evaluation games | 20 | Sufficient for promotion decisions |

**Expected milestones**:
- Iterations 1-5: Network learns to prefer center columns, avoids immediate losses
- Iterations 5-15: Network learns basic blocking and simple threats
- Iterations 15-30: Network develops 2-3 move tactics
- Iterations 30+: Plateau — architecture may need expansion

### Stage 2: Architecture Expansion (Future)

Once Stage 1 plateaus, expand the network:
1. Add batch normalization after each conv layer (training stability)
2. Add residual connections (deeper gradient flow)
3. Increase to 4-6 conv layers (longer-range pattern detection)
4. Increase filter counts (64 → 128 → 256)
5. Add dropout for regularization

### Stage 3: Hyperparameter Tuning (Future)

- Increase MCTS simulations (50 → 200) for stronger self-play
- Adjust learning rate schedule (cosine annealing or step decay)
- Experiment with Adam optimizer vs SGD
- Tune temperature schedule and Dirichlet noise parameters

---

## Key Design Decisions

### Why Self-Play Instead of Human Data?

1. **Unlimited data**: Self-play generates infinite training data
2. **No bias**: The AI explores strategies humans might miss
3. **Automatic curriculum**: As the AI improves, its self-play data becomes harder, creating
   a natural curriculum

### Why MCTS + Neural Network?

MCTS alone requires many simulations to play well. A neural network alone lacks the ability
to search ahead. Together:
- The **policy network** focuses MCTS on promising moves (reducing search breadth)
- The **value network** evaluates positions accurately (reducing search depth needed)
- **MCTS** generates improved training targets that are better than the raw network output

This creates a virtuous cycle: better network → better MCTS → better training data → better network.

### Why Not Just Use Q-Learning or Policy Gradient?

- **Q-learning**: Struggles with the large state space of Connect 4 (4.5 trillion states)
- **Policy gradient (REINFORCE)**: High variance, slow convergence
- **AlphaZero approach**: Combines the strengths of value estimation, policy learning,
  and search into a single coherent framework that has been proven on much harder games
  (Chess, Go, Shogi)

---

## Monitoring Training

The system provides real-time monitoring via the web UI:

1. **Training status**: Current phase (self-play/training/evaluation), iteration count
2. **Loss curves**: Value loss, policy loss, and total loss over iterations
3. **Model promotions**: Track when new best models are found
4. **Network visualization**: Weight heatmaps and distributions to diagnose training health
5. **Gameplay**: Play against the current best model to qualitatively assess strength
