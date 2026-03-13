# Connect 4 AI - Project Plan

## Overview

A full-stack Connect 4 application featuring human vs human play, human vs AI play powered by a deep reinforcement learning agent (AlphaZero-style), game storage/replay, and neural network visualization.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 14 (App Router, TypeScript, Tailwind CSS) |
| Backend API | FastAPI (Python 3.11+) |
| AI/ML | PyTorch (ResNet + MCTS, AlphaZero algorithm) |
| Database | SQLite (via SQLAlchemy) |
| Testing | pytest + pytest-bdd (backend), Jest + React Testing Library (frontend) |

## Phases

### Phase 1: Foundation (Game Engine + API)
1. Implement Connect 4 game engine with full rule enforcement
2. Set up FastAPI project structure with game state management
3. Create API endpoints for game creation, moves, and state queries
4. Set up SQLite database for game storage
5. Write BDD tests for game rules and API

### Phase 2: Neural Network & MCTS
1. Implement Residual CNN (dual-head: value + policy) in PyTorch
2. Implement Monte Carlo Tree Search (MCTS) with PUCT selection
3. Implement Agent class that combines NN + MCTS for move selection
4. Implement untrained model (random moves via uniform policy)
5. Wire up `/api/ai/move` endpoint
6. Write tests for NN predictions and MCTS behavior

### Phase 3: Training Pipeline
1. Implement self-play data generation
2. Implement memory system (short-term + long-term)
3. Implement training loop with minibatch sampling
4. Implement tournament evaluation (challenger vs best)
5. Implement model versioning and checkpointing
6. Create training management API endpoints
7. Write tests for training pipeline

### Phase 4: Frontend Game UI
1. Build Connect 4 board component with drop animations
2. Implement game mode selection (Human vs Human, Human vs AI)
3. Wire up API calls for AI moves
4. Add turn indicators, win detection display, game reset
5. Implement responsive design
6. Write component and integration tests

### Phase 5: Game Storage & Replay
1. Implement game save on completion
2. Build game history browser
3. Implement move-by-move replay with forward/back controls
4. Add game metadata (date, players, result, move count)

### Phase 6: Network Visualization
1. Implement architecture visualization endpoint (layer graph)
2. Implement weight visualization (heatmaps per layer per training phase)
3. Build training dashboard showing loss curves and model progression
4. Implement per-training-iteration weight snapshots
5. Build interactive visualization UI

### Phase 7: Integration & Polish
1. End-to-end testing
2. Docker Compose setup for full stack
3. README finalization
4. Performance optimization

## Key Algorithms

### AlphaZero Training Loop
```
repeat:
  1. SELF-PLAY: Best model plays itself for N episodes
     - MCTS (50 sims/move) guides move selection
     - Store (state, MCTS_policy, outcome) in memory
  2. RETRAIN: Train current model on memory buffer
     - Sample minibatches, train value + policy heads
  3. EVALUATE: Tournament between current and best
     - If current wins >57% games, promote to best
```

### Neural Network (Residual CNN)
- Input: 2×6×7 binary planes (current player pieces, opponent pieces)
- Body: 1 conv layer + 5 residual blocks (75 filters, 4×4 kernels)
- Value Head: Conv→BN→ReLU→Dense→tanh → scalar [-1,1]
- Policy Head: Conv→BN→ReLU→Dense → 42 logits (one per board cell)

### MCTS with PUCT
- Selection: Q + c_puct * P * sqrt(N_parent) / (1 + N_child)
- Expansion: NN evaluates leaf → creates child edges with priors
- Backpropagation: Update W, N, Q along the path
- Dirichlet noise at root for exploration during self-play

## Milestones

| Milestone | Deliverable | Definition of Done |
|-----------|-------------|-------------------|
| M1 | Playable game via API | Human can play full game through API |
| M2 | AI opponent | Human can play against untrained (random) AI |
| M3 | Training works | Self-play → retrain → evaluate loop runs |
| M4 | Web UI | Full game playable in browser |
| M5 | Smart AI | Trained model plays competitively |
| M6 | Replay & Viz | Games saved, replayable; network visualizable |
