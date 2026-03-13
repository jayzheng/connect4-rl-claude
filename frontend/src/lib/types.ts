export type GameMode = 'human_vs_human' | 'human_vs_ai';
export type GameStatus = 'in_progress' | 'completed' | 'draw';

export interface GameState {
  id: string;
  board: number[][];
  current_player: number; // 1 or 2
  allowed_columns: number[];
  is_end_game: boolean;
  winner: number; // 0 = none, 1 = player1, 2 = player2
  mode: GameMode;
  status: GameStatus;
  move_count: number;
}

export interface AIMoveResponse {
  column: number;
  action: number;
  value: number;
  policy: number[];
}

export interface GameHistoryItem {
  id: string;
  mode: GameMode;
  status: GameStatus;
  winner: number | null;
  created_at: string;
  completed_at: string | null;
  move_count: number;
}

export interface ReplayData {
  game: {
    id: string;
    mode: GameMode;
    status: GameStatus;
    winner: number | null;
  };
  moves: ReplayMove[];
}

export interface ReplayMove {
  move_number: number;
  player: number;
  column: number;
  board_state: number[];
}

export interface TrainingStatus {
  iteration: number;
  phase: string;
  memory_size: number;
  best_model_version: number;
  total_self_play_games: number;
  last_update: string | null;
  is_running: boolean;
}

export interface TrainingRecord {
  iteration: number;
  losses: { iteration: number; value_loss: number; policy_loss: number; total_loss: number }[];
  evaluation: {
    current_wins: number;
    best_wins: number;
    draws: number;
    promoted: boolean;
  };
  timestamp: string;
}

export interface NetworkArchitecture {
  layers: { name: string; type: string; params: number; shape?: number[] }[];
  total_params: number;
  trainable_params: number;
  summary: { block: string; shape: string; description: string }[];
}

export interface WeightData {
  version: number;
  heatmaps: { name: string; image: string; shape: number[]; stats: { mean: number; std: number; min: number; max: number } }[];
  distributions: { distributions: { name: string; mean: number; std: number; histogram: { counts: number[]; bin_edges: number[] } }[] };
}

export interface TrainingProgress {
  iterations: number[];
  value_losses: (number | null)[];
  policy_losses: (number | null)[];
  total_losses: (number | null)[];
  promotions: number[];
  total_iterations: number;
}
