'use client';

import Cell from './Cell';
import type { RecentMove } from '@/hooks/useGame';
import type { WinCell } from '@/lib/winDetection';

interface BoardProps {
  board: number[][]; // 6x7 grid, values 0, 1, 2
  allowedColumns: number[];
  onColumnClick: (col: number) => void;
  disabled?: boolean;
  recentMoves?: RecentMove[];
  winningCells?: WinCell[];
}

export default function Board({ board, allowedColumns, onColumnClick, disabled, recentMoves = [], winningCells = [] }: BoardProps) {
  return (
    <div className="inline-block">
      {/* Column indicators */}
      <div className="flex">
        {Array.from({ length: 7 }, (_, col) => (
          <div
            key={`indicator-${col}`}
            className={`w-14 h-6 sm:w-16 sm:h-8 flex items-center justify-center text-sm font-bold ${
              allowedColumns.includes(col) && !disabled
                ? 'text-blue-400 cursor-pointer hover:text-blue-300'
                : 'text-gray-600'
            }`}
            onClick={() => !disabled && allowedColumns.includes(col) && onColumnClick(col)}
          >
            ▼
          </div>
        ))}
      </div>

      {/* Board grid */}
      <div className="rounded-lg overflow-hidden shadow-2xl border-4 border-blue-800">
        {board.map((row, rowIdx) => (
          <div key={`row-${rowIdx}`} className="flex">
            {row.map((cell, colIdx) => {
              const isRecent = recentMoves.some(m => m.row === rowIdx && m.col === colIdx);
              const isWinning = winningCells.some(w => w.row === rowIdx && w.col === colIdx);
              return (
                <Cell
                  key={`cell-${rowIdx}-${colIdx}`}
                  value={cell === 0 ? 0 : cell === 1 ? 1 : 2}
                  onClick={() => !disabled && allowedColumns.includes(colIdx) && onColumnClick(colIdx)}
                  isRecent={isRecent}
                  isWinning={isWinning}
                />
              );
            })}
          </div>
        ))}
      </div>
    </div>
  );
}
