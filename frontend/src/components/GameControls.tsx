'use client';

import { GameState } from '@/lib/types';

interface GameControlsProps {
  game: GameState;
  aiThinking: boolean;
  onNewGame: () => void;
}

export default function GameControls({ game, aiThinking, onNewGame }: GameControlsProps) {
  const getStatusText = () => {
    if (game.is_end_game) {
      if (game.winner === 1) return 'Player 1 (Red) Wins!';
      if (game.winner === 2) return 'Player 2 (Yellow) Wins!';
      return "It's a Draw!";
    }
    if (aiThinking) return 'AI is thinking...';
    const playerName = game.current_player === 1 ? 'Player 1 (Red)' : 'Player 2 (Yellow)';
    return `${playerName}'s Turn`;
  };

  const getStatusColor = () => {
    if (game.is_end_game) {
      if (game.winner === 1) return 'text-red-400';
      if (game.winner === 2) return 'text-yellow-400';
      return 'text-gray-400';
    }
    return game.current_player === 1 ? 'text-red-400' : 'text-yellow-400';
  };

  return (
    <div className="flex flex-col items-center gap-4">
      <div className={`text-xl font-bold ${getStatusColor()}`}>
        {getStatusText()}
      </div>

      <div className="flex items-center gap-4 text-sm text-gray-400">
        <span>Mode: {game.mode === 'human_vs_ai' ? 'vs AI' : 'vs Human'}</span>
        <span>Moves: {game.move_count}</span>
      </div>

      {/* Fixed-height container so layout doesn't shift when spinner appears/disappears */}
      <div className="h-7 flex items-center justify-center">
        {aiThinking && (
          <div className="flex items-center gap-2 text-purple-400">
            <div className="animate-spin h-5 w-5 border-2 border-purple-400 border-t-transparent rounded-full" />
            <span>AI analyzing position...</span>
          </div>
        )}
      </div>

      <button
        onClick={onNewGame}
        className="px-6 py-2 bg-gray-700 hover:bg-gray-600 text-white rounded-lg transition-colors"
      >
        New Game
      </button>
    </div>
  );
}
