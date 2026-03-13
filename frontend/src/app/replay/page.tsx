'use client';

import { useEffect, useState, useCallback, useRef } from 'react';
import { useSearchParams } from 'next/navigation';
import { Suspense } from 'react';
import Board from '@/components/Board';
import ReplayControls from '@/components/ReplayControls';
import GameHistory from '@/components/GameHistory';
import { api } from '@/lib/api';
import { ReplayData } from '@/lib/types';

function ReplayContent() {
  const searchParams = useSearchParams();
  const gameId = searchParams.get('id');

  const [replay, setReplay] = useState<ReplayData | null>(null);
  const [currentMove, setCurrentMove] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const intervalRef = useRef<NodeJS.Timeout | null>(null);

  useEffect(() => {
    if (gameId) {
      api.getReplay(gameId)
        .then(data => { setReplay(data); setCurrentMove(0); })
        .catch(e => setError(e instanceof Error ? e.message : 'Failed to load replay'));
    }
  }, [gameId]);

  const buildBoard = useCallback((moveIndex: number): number[][] => {
    const board = Array.from({ length: 6 }, () => Array(7).fill(0));
    if (!replay) return board;

    for (let i = 0; i < moveIndex && i < replay.moves.length; i++) {
      const move = replay.moves[i];
      for (let row = 5; row >= 0; row--) {
        if (board[row][move.column] === 0) {
          board[row][move.column] = move.player;
          break;
        }
      }
    }
    return board;
  }, [replay]);

  useEffect(() => {
    if (playing && replay) {
      intervalRef.current = setInterval(() => {
        setCurrentMove(prev => {
          if (prev >= replay.moves.length) {
            setPlaying(false);
            return prev;
          }
          return prev + 1;
        });
      }, 800);
    }
    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current);
    };
  }, [playing, replay]);

  if (!gameId) {
    return (
      <div className="flex flex-col items-center gap-8">
        <h1 className="text-3xl font-bold text-white">Game Replay</h1>
        <p className="text-gray-400">Select a game from history to replay</p>
        <GameHistory />
      </div>
    );
  }

  if (error) return <div className="text-red-400 text-center">{error}</div>;
  if (!replay) return <div className="text-gray-400 text-center">Loading replay...</div>;

  const board = buildBoard(currentMove);
  const totalMoves = replay.moves.length;

  return (
    <div className="flex flex-col items-center gap-8">
      <h1 className="text-3xl font-bold text-white">Game Replay</h1>
      <div className="text-gray-300">
        {replay.game.mode === 'human_vs_ai' ? 'Human vs AI' : 'Human vs Human'}
        {' - '}
        {replay.game.status === 'completed'
          ? `Player ${replay.game.winner} wins`
          : 'Draw'}
      </div>
      <Board board={board} allowedColumns={[]} onColumnClick={() => {}} disabled={true} />
      <ReplayControls
        currentMove={currentMove}
        totalMoves={totalMoves}
        playing={playing}
        onStepBack={() => { setPlaying(false); setCurrentMove(m => Math.max(0, m - 1)); }}
        onStepForward={() => { setPlaying(false); setCurrentMove(m => Math.min(totalMoves, m + 1)); }}
        onPlay={() => setPlaying(true)}
        onPause={() => setPlaying(false)}
        onJumpTo={(m) => { setPlaying(false); setCurrentMove(m); }}
      />
    </div>
  );
}

export default function ReplayPage() {
  return (
    <Suspense fallback={<div className="text-gray-400 text-center">Loading...</div>}>
      <ReplayContent />
    </Suspense>
  );
}
