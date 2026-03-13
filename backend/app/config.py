"""Configuration constants for the Connect 4 AI system."""

# Game
BOARD_ROWS = 6
BOARD_COLS = 7
ACTION_SIZE = BOARD_ROWS * BOARD_COLS  # 42 (one per cell for NN output)
NUM_COLUMNS = BOARD_COLS  # actual playable actions (drop into column)

# Neural Network (3-conv + BN architecture)
CONV1_FILTERS = 32    # Layer 1: first conv output channels
CONV2_FILTERS = 64    # Layer 3: second conv output channels
CONV3_FILTERS = 64    # Layer 5: third conv output channels (adds depth without blowing up FC)
FC_HIDDEN = 256       # Layer 7: fully-connected hidden size (doubled for more capacity)
REG_CONST = 0.0001    # L2 weight decay
LEARNING_RATE = 0.01  # SGD learning rate
MOMENTUM = 0.9        # SGD momentum

# MCTS — 200 sims is critical: gives the search enough budget to reliably
# find 3-4 ply combinations (e.g. "if I don't block here, they win next turn")
MCTS_SIMS = 200
CPUCT = 1.0
EPSILON = 0.3         # Increased from 0.2: more Dirichlet noise → more exploration
ALPHA = 0.8

# Training
EPISODES = 30
MEMORY_SIZE = 30000
TURNS_UNTIL_TAU0 = 10
BATCH_SIZE = 128      # Larger batches = more stable gradient estimates
TRAINING_LOOPS = 15   # More gradient steps per iteration
EVAL_EPISODES = 20
SCORING_THRESHOLD = 1.3

# Paths
import os
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(BASE_DIR, "trained_models")
DB_PATH = os.path.join(BASE_DIR, "connect4.db")
