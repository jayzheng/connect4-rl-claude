'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { api } from '@/lib/api';
import { GameHistoryItem } from '@/lib/types';

export default function GameHistory() {
  const [games, setGames] = useState<GameHistoryItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.getGameHistory()
      .then(setGames)
      .catch(() => setGames([]))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="text-gray-400">Loading games...</div>;
  if (games.length === 0) return <div className="text-gray-400">No completed games yet.</div>;

  return (
    <div className="w-full max-w-2xl">
      <h3 className="text-lg font-semibold text-white mb-4">Game History</h3>
      <div className="space-y-2">
        {games.map(game => (
          <Link
            key={game.id}
            href={`/replay?id=${game.id}`}
            className="block p-4 bg-gray-800 rounded-lg hover:bg-gray-700 transition-colors"
          >
            <div className="flex justify-between items-center">
              <div>
                <span className="text-white font-medium">
                  {game.mode === 'human_vs_ai' ? 'vs AI' : 'vs Human'}
                </span>
                <span className="text-gray-400 ml-3">
                  {game.move_count} moves
                </span>
              </div>
              <div className="flex items-center gap-3">
                <span className={
                  game.status === 'completed'
                    ? game.winner === 1 ? 'text-red-400' : 'text-yellow-400'
                    : 'text-gray-400'
                }>
                  {game.status === 'completed'
                    ? `Player ${game.winner} wins`
                    : 'Draw'}
                </span>
                <span className="text-gray-500 text-sm">
                  {game.completed_at ? new Date(game.completed_at).toLocaleDateString() : ''}
                </span>
              </div>
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
}
