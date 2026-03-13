'use client';

import { useMemo } from 'react';
import { useGame } from '@/hooks/useGame';
import Board from '@/components/Board';
import ModeSelector from '@/components/ModeSelector';
import GameControls from '@/components/GameControls';
import { findWinningCells } from '@/lib/winDetection';

export default function PlayPage() {
  const { game, loading, error, aiThinking, recentMoves, startGame, makeMove, resetGame } = useGame();

  const winningCells = useMemo(() => {
    if (!game || !game.is_end_game || game.winner === 0) return [];
    return findWinningCells(game.board);
  }, [game]);

  const showOverlay = game?.is_end_game && game.winner !== 0;

  return (
    <div className="flex flex-col items-center gap-8">
      <h1 className="text-3xl font-bold text-white">Play Connect 4</h1>

      {error && (
        <div className="px-4 py-2 bg-red-900/50 border border-red-700 rounded-lg text-red-300">
          {error}
        </div>
      )}

      {!game ? (
        <ModeSelector onSelect={startGame} loading={loading} />
      ) : (
        <>
          <GameControls game={game} aiThinking={aiThinking} onNewGame={resetGame} />

          <div className="relative inline-block">
            <Board
              board={game.board}
              allowedColumns={game.allowed_columns}
              onColumnClick={makeMove}
              disabled={game.is_end_game || aiThinking}
              recentMoves={recentMoves}
              winningCells={winningCells}
            />

            {/* Win/loss overlay */}
            {showOverlay && (
              <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
                <div className="bg-black/70 backdrop-blur-sm rounded-2xl px-8 py-5 shadow-2xl border border-white/20">
                  <p className={`text-3xl font-extrabold text-center ${
                    game.winner === 1 ? 'text-red-400' : 'text-yellow-400'
                  }`}>
                    {game.mode === 'human_vs_ai'
                      ? game.winner === 1
                        ? 'You have won!'
                        : 'The AI has won!'
                      : game.winner === 1
                        ? 'Player 1 wins!'
                        : 'Player 2 wins!'}
                  </p>
                </div>
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
}
