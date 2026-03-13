# Connect 4 AI - Architecture

## System Architecture

```
┌─────────────────────────────────────────────────────┐
│                    Next.js Frontend                  │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌────────┐ │
│  │ Game     │ │ Replay   │ │ Training │ │ Network│ │
│  │ Board    │ │ Viewer   │ │ Dashboard│ │ Viz    │ │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └───┬────┘ │
│       └─────────────┴────────────┴───────────┘      │
│                         │ HTTP/REST                  │
└─────────────────────────┼───────────────────────────┘
                          │
┌─────────────────────────┼───────────────────────────┐
│                    FastAPI Backend                    │
│  ┌──────────────────────┴──────────────────────────┐│
│  │              API Router Layer                     ││
│  │  /api/game/*  /api/ai/*  /api/train/*  /api/viz/*││
│  └──────────┬────────┬──────────┬──────────┬───────┘│
│  ┌──────────┴──┐ ┌───┴────┐ ┌───┴────┐ ┌──┴──────┐│
│  │ Game Engine │ │ Agent  │ │Training│ │ Viz     ││
│  │ (Rules,    │ │ (MCTS +│ │Pipeline│ │ Service ││
│  │  State)    │ │  NN)   │ │        │ │         ││
│  └──────┬─────┘ └───┬────┘ └───┬────┘ └────┬────┘│
│         │           │          │            │      │
│  ┌──────┴───────────┴──────────┴────────────┴────┐│
│  │           PyTorch Neural Network               ││
│  │     Residual CNN (Value + Policy Heads)        ││
│  └────────────────────┬──────────────────────────┘│
│                       │                            │
│  ┌────────────────────┴──────────────────────────┐│
│  │          SQLite Database (SQLAlchemy)          ││
│  │   Games │ Moves │ Models │ Training Logs      ││
│  └───────────────────────────────────────────────┘│
└──────────────────────────────────────────────────┘
```

## Directory Structure

```
connect4/
├── Plan.md
├── architecture.md
├── tasks.md
├── README.md
├── backend/
│   ├── pyproject.toml
│   ├── app/
│   │   ├── main.py                 # FastAPI app entry
│   │   ├── config.py               # Configuration constants
│   │   ├── database.py             # SQLAlchemy setup
│   │   ├── models/                 # DB models
│   │   │   ├── game_record.py
│   │   │   └── training_record.py
│   │   ├── game/
│   │   │   ├── engine.py           # Connect4 game logic
│   │   │   └── state.py            # GameState class
│   │   ├── ai/
│   │   │   ├── network.py          # ResidualCNN (PyTorch)
│   │   │   ├── mcts.py             # MCTS implementation
│   │   │   ├── agent.py            # Agent (NN + MCTS)
│   │   │   └── memory.py           # Training memory buffer
│   │   ├── training/
│   │   │   ├── self_play.py        # Self-play game generation
│   │   │   ├── trainer.py          # Training loop
│   │   │   ├── evaluator.py        # Tournament evaluation
│   │   │   └── pipeline.py         # Full training pipeline
│   │   ├── visualization/
│   │   │   └── network_viz.py      # Weight/architecture viz
│   │   └── routers/
│   │       ├── game_router.py      # Game CRUD + moves
│   │       ├── ai_router.py        # AI move endpoint
│   │       ├── training_router.py  # Training management
│   │       └── viz_router.py       # Visualization data
│   └── tests/
│       ├── conftest.py
│       ├── features/               # BDD feature files
│       │   ├── game_rules.feature
│       │   ├── ai_moves.feature
│       │   └── training.feature
│       ├── step_defs/              # BDD step definitions
│       │   ├── test_game_rules.py
│       │   ├── test_ai_moves.py
│       │   └── test_training.py
│       └── unit/
│           ├── test_engine.py
│           ├── test_mcts.py
│           ├── test_network.py
│           └── test_agent.py
├── frontend/
│   ├── package.json
│   ├── next.config.js
│   ├── tailwind.config.ts
│   ├── tsconfig.json
│   ├── src/
│   │   ├── app/
│   │   │   ├── layout.tsx
│   │   │   ├── page.tsx            # Home / mode selection
│   │   │   ├── play/
│   │   │   │   └── page.tsx        # Game play page
│   │   │   ├── replay/
│   │   │   │   └── page.tsx        # Game replay page
│   │   │   ├── training/
│   │   │   │   └── page.tsx        # Training dashboard
│   │   │   └── visualization/
│   │   │       └── page.tsx        # Network visualization
│   │   ├── components/
│   │   │   ├── Board.tsx           # Connect 4 board
│   │   │   ├── Cell.tsx            # Individual cell
│   │   │   ├── GameControls.tsx    # Mode select, reset, etc.
│   │   │   ├── ModeSelector.tsx    # Human/AI mode picker
│   │   │   ├── ReplayControls.tsx  # Replay navigation
│   │   │   ├── GameHistory.tsx     # List of saved games
│   │   │   ├── TrainingStatus.tsx  # Training progress
│   │   │   └── NetworkGraph.tsx    # NN architecture graph
│   │   ├── hooks/
│   │   │   ├── useGame.ts          # Game state management
│   │   │   └── useApi.ts           # API client hook
│   │   ├── lib/
│   │   │   ├── api.ts              # API client
│   │   │   └── types.ts            # TypeScript interfaces
│   │   └── styles/
│   │       └── globals.css
│   └── __tests__/
│       ├── components/
│       │   ├── Board.test.tsx
│       │   └── GameControls.test.tsx
│       └── hooks/
│           └── useGame.test.ts
└── docker-compose.yml
```

## Data Models

### Game Record
```
GameRecord {
  id: UUID
  mode: "human_vs_human" | "human_vs_ai"
  status: "in_progress" | "completed" | "draw"
  winner: 1 | 2 | null
  ai_model_version: string | null
  created_at: datetime
  completed_at: datetime | null
}
```

### Move Record
```
MoveRecord {
  id: UUID
  game_id: UUID (FK → GameRecord)
  move_number: int
  player: 1 | 2
  column: int (0-6)
  board_state: string (JSON serialized)
  created_at: datetime
}
```

### Training Record
```
TrainingRecord {
  id: UUID
  iteration: int
  self_play_games: int
  memory_size: int
  training_loss_value: float
  training_loss_policy: float
  best_model_version: int
  tournament_score: string
  model_promoted: bool
  weight_snapshot_path: string
  created_at: datetime
}
```

## API Endpoints

### Game Management
| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/game/new` | Create new game |
| GET | `/api/game/{id}` | Get game state |
| POST | `/api/game/{id}/move` | Make a move |
| GET | `/api/game/history` | List completed games |
| GET | `/api/game/{id}/replay` | Get all moves for replay |

### AI
| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/ai/move` | Get AI move for board state |
| GET | `/api/ai/models` | List available model versions |

### Training
| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/training/start` | Start training pipeline |
| POST | `/api/training/stop` | Stop training |
| GET | `/api/training/status` | Get training status |
| GET | `/api/training/history` | Get training iteration history |

### Visualization
| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/viz/architecture` | Get network architecture graph |
| GET | `/api/viz/weights/{version}` | Get weight heatmaps for model version |
| GET | `/api/viz/training-progress` | Loss curves and metrics over time |

## Neural Network Architecture (PyTorch)

```python
ResidualCNN(
  Input: [batch, 2, 6, 7]

  ConvBlock:    Conv2d(2→75, 4×4, pad=same) → BN → LeakyReLU

  ResBlock ×5:  Conv2d(75→75, 4×4, pad=same) → BN → LeakyReLU
                Conv2d(75→75, 4×4, pad=same) → BN
                + skip connection → LeakyReLU

  ValueHead:    Conv2d(75→1, 1×1) → BN → LeakyReLU → Flatten
                → Linear(42→20) → LeakyReLU → Linear(20→1) → Tanh

  PolicyHead:   Conv2d(75→2, 1×1) → BN → LeakyReLU → Flatten
                → Linear(84→42)   [raw logits]
)

Loss = 0.5 * MSE(value) + 0.5 * CrossEntropy(policy, masked)
Optimizer = SGD(lr=0.1, momentum=0.9, weight_decay=0.0001)
```

## MCTS Algorithm

```
function MCTS_search(root_state, neural_network, num_simulations=50):
  root = get_or_create_node(root_state)

  for sim in 1..num_simulations:
    node = root
    path = []

    # SELECTION (PUCT)
    while node is expanded and not terminal:
      best_edge = argmax(Q + cpuct * P * sqrt(N_parent) / (1 + N))
      path.append(best_edge)
      node = best_edge.child

    # EXPANSION + EVALUATION
    if not terminal:
      value, policy = neural_network.predict(node.state)
      for action in node.legal_actions:
        child = create_node(node.state.take_action(action))
        edge = Edge(prior=policy[action])
        node.add_edge(action, edge, child)
    else:
      value = game_outcome

    # BACKPROPAGATION
    for edge in reversed(path):
      edge.N += 1
      edge.W += value * direction
      edge.Q = edge.W / edge.N

  # MOVE SELECTION
  pi = visit_counts^(1/tau) / sum(visit_counts^(1/tau))
  return pi, selected_action
```
