'use client';

import { useState, useCallback } from 'react';
import { api } from '@/lib/api';
import { GameState, GameMode } from '@/lib/types';

export interface RecentMove {
  row: number;
  col: number;
  player: number; // 1 or 2
}

/** Find the row a piece landed in by diffing old and new boards for a given column. */
function findLandingRow(oldBoard: number[][], newBoard: number[][], col: number): number {
  for (let row = 0; row < newBoard.length; row++) {
    if (oldBoard[row][col] === 0 && newBoard[row][col] !== 0) {
      return row;
    }
  }
  return -1;
}

export function useGame() {
  const [game, setGame] = useState<GameState | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [aiThinking, setAiThinking] = useState(false);
  const [recentMoves, setRecentMoves] = useState<RecentMove[]>([]);

  const startGame = useCallback(async (mode: GameMode) => {
    setLoading(true);
    setError(null);
    setRecentMoves([]);
    try {
      const newGame = await api.createGame(mode);
      setGame(newGame);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to create game');
    } finally {
      setLoading(false);
    }
  }, []);

  const makeMove = useCallback(async (column: number) => {
    if (!game || game.is_end_game || aiThinking) return;

    setError(null);
    try {
      const prevBoard = game.board;
      const updated = await api.makeMove(game.id, column);
      setGame(updated);

      // Track the human move
      const humanRow = findLandingRow(prevBoard, updated.board, column);
      const humanMove: RecentMove = { row: humanRow, col: column, player: 1 };
      setRecentMoves([humanMove]);

      // If playing against AI and game isn't over, get AI move
      if (game.mode === 'human_vs_ai' && !updated.is_end_game) {
        setAiThinking(true);
        try {
          // Convert board for AI: player 1 = 1, player 2 = -1
          const aiBoard = updated.board.map(row =>
            row.map(cell => (cell === 0 ? 0 : cell === 1 ? 1 : -1))
          );
          const aiResponse = await api.getAIMove(aiBoard, -1); // AI is player 2 = -1
          const afterAiBoard = updated.board;
          const aiUpdated = await api.makeMove(updated.id, aiResponse.column);
          setGame(aiUpdated);

          // Track both recent moves (human + AI)
          const aiRow = findLandingRow(afterAiBoard, aiUpdated.board, aiResponse.column);
          const aiMove: RecentMove = { row: aiRow, col: aiResponse.column, player: 2 };
          setRecentMoves([humanMove, aiMove]);
        } catch (e) {
          setError(e instanceof Error ? e.message : 'AI move failed');
        } finally {
          setAiThinking(false);
        }
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Move failed');
    }
  }, [game, aiThinking]);

  const resetGame = useCallback(() => {
    setGame(null);
    setError(null);
    setAiThinking(false);
    setRecentMoves([]);
  }, []);

  return {
    game,
    loading,
    error,
    aiThinking,
    recentMoves,
    startGame,
    makeMove,
    resetGame,
  };
}
