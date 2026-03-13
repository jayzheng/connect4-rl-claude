'use client';

interface CellProps {
  value: number; // 0 = empty, 1 = player1 (red), 2 = player2 (yellow)
  onClick?: () => void;
  isWinning?: boolean;
  isRecent?: boolean; // highlight as one of the last two moves
}

export default function Cell({ value, onClick, isWinning, isRecent }: CellProps) {
  const colors: Record<number, string> = {
    0: 'bg-white',
    1: 'bg-red-500',
    2: 'bg-yellow-400',
  };

  const recentRing = isRecent && !isWinning ? 'ring-[3px] ring-white/80' : '';

  return (
    <div
      className="w-14 h-14 sm:w-16 sm:h-16 bg-blue-600 p-1 cursor-pointer hover:bg-blue-500 transition-colors"
      onClick={onClick}
    >
      <div
        className={`relative w-full h-full rounded-full ${colors[value]} ${recentRing} transition-all duration-200`}
      >
        {isWinning && (
          <span className="absolute inset-0 flex items-center justify-center text-white text-2xl drop-shadow-[0_1px_2px_rgba(0,0,0,0.5)] select-none">
            ★
          </span>
        )}
      </div>
    </div>
  );
}
