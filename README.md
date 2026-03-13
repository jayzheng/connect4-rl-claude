# Connect 4 AI

A full-stack Connect 4 game with a deep reinforcement learning AI opponent. Play against another human or challenge an AlphaZero-style AI trained via self-play.

## Features

- **Human vs Human**: Two players take turns on the same board
- **Human vs AI**: Play against a neural network trained with reinforcement learning
- **AlphaZero Training Pipeline**: Self-play → neural network training → evaluation loop
- **Game Replay**: Save and replay completed games move-by-move
- **Network Visualization**: Visualize the neural network architecture, weights, and training progress

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Frontend | Next.js 14, TypeScript, Tailwind CSS |
| Backend | FastAPI, Python 3.11+ |
| AI/ML | PyTorch, MCTS (Monte Carlo Tree Search) |
| Database | SQLite via SQLAlchemy |
| Testing | pytest-bdd (backend), Jest (frontend) |

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- npm or yarn

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -e ".[dev]"
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

The frontend runs at `http://localhost:3000` and the API at `http://localhost:8000`.

## How to Play

### Connect 4 Rules
1. The game is played on a vertical 6-row × 7-column grid
2. Two players alternate turns dropping colored discs into columns
3. Discs fall to the lowest available position in the chosen column
4. **Win condition**: First player to connect 4 discs in a row (horizontal, vertical, or diagonal) wins
5. **Draw**: If all 42 cells are filled with no winner, the game is a draw

### Game Modes
- **Human vs Human**: Click a column to drop your piece, then pass to the other player
- **Human vs AI**: You play as Player 1 (red). The AI responds automatically after your move

## AI Architecture

The AI uses an **AlphaZero-style** approach combining:

1. **Residual CNN**: A deep neural network with:
   - Input: 2×6×7 binary planes (your pieces + opponent's pieces)
   - Body: 5 residual blocks with 75 filters each
   - Value Head: Predicts win probability [-1, 1]
   - Policy Head: Predicts move probabilities over 42 positions

2. **Monte Carlo Tree Search (MCTS)**: Searches ahead using the neural network to evaluate positions and guide exploration

3. **Self-Play Training**: The AI improves by playing against itself:
   - Generate training data through self-play games
   - Train the neural network on the collected data
   - Evaluate the new model against the previous best
   - Promote if the new model wins convincingly

## API Documentation

Once the backend is running, visit `http://localhost:8000/docs` for interactive Swagger documentation.

### Key Endpoints

| Endpoint | Description |
|----------|-------------|
| `POST /api/game/new` | Create a new game |
| `POST /api/game/{id}/move` | Make a move |
| `GET /api/game/{id}` | Get game state |
| `POST /api/ai/move` | Get AI's next move |
| `POST /api/training/start` | Start training pipeline |
| `GET /api/training/status` | Check training progress |
| `GET /api/viz/architecture` | Network architecture data |
| `GET /api/viz/weights/{version}` | Weight visualizations |

## Project Structure

```
connect4/
├── backend/          # FastAPI + PyTorch backend
│   ├── app/
│   │   ├── game/     # Game engine
│   │   ├── ai/       # Neural network, MCTS, Agent
│   │   ├── training/ # RL training pipeline
│   │   ├── visualization/  # Network viz
│   │   └── routers/  # API endpoints
│   └── tests/        # BDD + unit tests
├── frontend/         # Next.js frontend
│   ├── src/
│   │   ├── app/      # Pages (play, replay, training, viz)
│   │   ├── components/  # React components
│   │   └── lib/      # API client, types
│   └── __tests__/    # Component tests
├── Plan.md           # Project plan
├── architecture.md   # System architecture
├── tasks.md          # Task breakdown
└── README.md         # This file
```

## Development

### Running Tests

```bash
# Backend tests
cd backend
pytest -v

# Frontend tests
cd frontend
npm test
```

### Training the AI

1. Start the backend server
2. Navigate to the Training page in the UI, or:
```bash
curl -X POST http://localhost:8000/api/training/start
```
3. Monitor progress at `http://localhost:3000/training`

## License

MIT
