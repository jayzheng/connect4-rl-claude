'use client';

import { GameMode } from '@/lib/types';

interface ModeSelectorProps {
  onSelect: (mode: GameMode) => void;
  loading?: boolean;
}

export default function ModeSelector({ onSelect, loading }: ModeSelectorProps) {
  return (
    <div className="flex flex-col items-center gap-6">
      <h2 className="text-2xl font-bold text-white">Select Game Mode</h2>
      <div className="flex gap-4">
        <button
          onClick={() => onSelect('human_vs_human')}
          disabled={loading}
          className="px-8 py-4 bg-blue-600 hover:bg-blue-500 text-white rounded-xl text-lg font-semibold
                     shadow-lg transition-all hover:scale-105 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <div className="text-3xl mb-2">👥</div>
          Human vs Human
        </button>
        <button
          onClick={() => onSelect('human_vs_ai')}
          disabled={loading}
          className="px-8 py-4 bg-purple-600 hover:bg-purple-500 text-white rounded-xl text-lg font-semibold
                     shadow-lg transition-all hover:scale-105 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <div className="text-3xl mb-2">🤖</div>
          Human vs AI
        </button>
      </div>
    </div>
  );
}
