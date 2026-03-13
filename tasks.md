# Connect 4 AI - Task Breakdown

## Legend
- [ ] Not started
- [~] In progress
- [x] Completed

---

## Phase 1: Foundation

### 1.1 Project Setup
- [x] Initialize FastAPI backend with pyproject.toml
- [x] Initialize Next.js frontend with TypeScript + Tailwind
- [x] Set up SQLite database with SQLAlchemy
- [x] Configure CORS middleware
- [x] Set up testing frameworks (pytest-bdd, Jest)

### 1.2 Game Engine
- [x] Implement `GameState` class (board representation, binary encoding, allowed actions)
- [x] Implement `Game` class (reset, step, win detection, identity transforms)
- [x] Implement win condition checking (horizontal, vertical, diagonal)
- [x] Implement draw detection (full board)
- [x] Write BDD feature: `game_rules.feature`
- [x] Write step definitions for game rules

### 1.3 Game API
- [x] POST `/api/game/new` - Create game with mode selection
- [x] GET `/api/game/{id}` - Get current game state
- [x] POST `/api/game/{id}/move` - Make a move (validates column, checks gravity)
- [x] GET `/api/game/history/list` - List completed games with pagination
- [x] GET `/api/game/{id}/replay` - Get ordered move list for replay
- [x] Write API integration tests

---

## Phase 2: Neural Network & MCTS

### 2.1 Neural Network
- [x] Implement `ConvBlock` (Conv2d -> BatchNorm -> LeakyReLU)
- [x] Implement `ResidualBlock` (two ConvBlocks + skip connection)
- [x] Implement `ResidualCNN` with value head and policy head
- [x] Implement `convert_to_model_input` (state -> tensor)
- [x] Implement masked policy loss function
- [x] Implement model save/load with versioning
- [x] Write unit tests for network shapes and forward pass (covered by BDD AI tests)

### 2.2 MCTS
- [x] Implement `Node` class (state, edges, leaf detection)
- [x] Implement `Edge` class (N, W, Q, P statistics)
- [x] Implement `MCTS` class with transposition table
- [x] Implement `move_to_leaf` (PUCT selection with Dirichlet noise)
- [x] Implement `back_fill` (backpropagation with direction flipping)
- [x] Implement tree reuse across moves
- [x] Write unit tests for MCTS selection and backpropagation (covered by BDD AI tests)

### 2.3 Agent
- [x] Implement `Agent` class combining NN + MCTS
- [x] Implement `act(state, tau)` - full MCTS search -> action selection
- [x] Implement `get_predictions(state)` - NN inference with action masking
- [x] Implement `_simulate` - leaf expansion using NN
- [x] Implement untrained model (random uniform policy)
- [x] Wire up `POST /api/ai/move` endpoint
- [x] Write BDD feature: `ai_moves.feature`

---

## Phase 3: Training Pipeline

### 3.1 Memory System
- [x] Implement `Memory` class with short-term and long-term buffers
- [x] Implement `commit_stmemory` with data augmentation (horizontal flip)
- [x] Implement `commit_ltmemory` with max size enforcement
- [x] Write tests for memory operations (covered by BDD training tests)

### 3.2 Self-Play
- [x] Implement `play_matches` function (agent vs agent)
- [x] Implement temperature scheduling (tau=1 early, tau=0 late)
- [x] Implement value assignment after game completion
- [x] Write tests for self-play data generation

### 3.3 Training Loop
- [x] Implement minibatch training (sample from long-term memory)
- [x] Implement training with dual loss (value MSE + policy CE)
- [x] Implement training metrics logging
- [x] Write tests for training convergence on toy data

### 3.4 Evaluation & Model Management
- [x] Implement tournament between current and best models
- [x] Implement promotion logic (scoring threshold = 1.3)
- [x] Implement model checkpointing with version numbers
- [x] Implement weight snapshot saving per training iteration
- [x] Write BDD feature: `training.feature`

### 3.5 Training API
- [x] POST `/api/training/start` - Launch training in background
- [x] POST `/api/training/stop` - Graceful stop
- [x] GET `/api/training/status` - Current iteration, memory size, etc.
- [x] GET `/api/training/history` - All iteration records

---

## Phase 4: Frontend

### 4.1 Core Components
- [x] `Board` component (6x7 grid with column drop zones)
- [x] `Cell` component (empty, player 1 red, player 2 yellow)
- [x] Drop animation on piece placement
- [x] `ModeSelector` component (Human vs Human, Human vs AI)
- [x] `GameControls` (new game, reset, status display)
- [x] Turn indicator and win/draw display

### 4.2 Game Logic Integration
- [x] `useGame` hook (state management, move validation)
- [x] API client for backend communication
- [x] Human vs Human local play
- [x] Human vs AI play (API calls for AI moves)
- [x] Loading state while AI thinks

### 4.3 Testing
- [x] Board rendering tests
- [x] Cell component tests
- [x] ModeSelector tests
- [x] GameControls tests
- [x] ReplayControls tests
- [x] API mock tests

---

## Phase 5: Game Storage & Replay

### 5.1 Storage
- [x] Auto-save completed games (via game_router move endpoint)
- [x] Game history page with list view (GameHistory component)
- [x] Game metadata display (date, mode, result, moves)

### 5.2 Replay
- [x] `ReplayControls` (play, pause, step forward, step back, speed)
- [x] Board state reconstruction from move history
- [x] Move-by-move replay with animation
- [x] Jump to specific move number

---

## Phase 6: Network Visualization

### 6.1 Architecture Visualization
- [x] GET `/api/viz/architecture` - Return layer graph data
- [x] Render network architecture table (layers, shapes, params)

### 6.2 Weight Visualization
- [x] Save weight snapshots during training
- [x] GET `/api/viz/weights/{version}` - Return weight heatmap data
- [x] GET `/api/viz/weights/current` - Current model weights
- [x] Render weight heatmaps per layer
- [x] Weight distribution statistics

### 6.3 Training Progress
- [x] GET `/api/viz/training-progress` - Loss curves, win rates
- [x] Training loss bar charts (value, policy, total)
- [x] Model version timeline with promotion markers

---

## Phase 7: Integration

### 7.1 End-to-End
- [x] Backend starts successfully (FastAPI with lifespan events)
- [x] Frontend builds successfully (Next.js production build)
- [x] Backend tests pass (16/16 BDD scenarios)
- [x] Frontend tests pass (43/43 component + API tests)
- [ ] Cross-browser testing

### 7.2 DevOps
- [ ] Docker Compose (frontend + backend + volumes)
- [ ] Environment configuration
- [x] Production build optimization (Next.js Turbopack)

### 7.3 Documentation
- [ ] Final README with screenshots
- [x] API documentation (auto-generated by FastAPI at /docs)
- [ ] Setup and usage instructions
