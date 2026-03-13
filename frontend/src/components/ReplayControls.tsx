'use client';

interface ReplayControlsProps {
  currentMove: number;
  totalMoves: number;
  playing: boolean;
  onStepBack: () => void;
  onStepForward: () => void;
  onPlay: () => void;
  onPause: () => void;
  onJumpTo: (move: number) => void;
}

export default function ReplayControls({
  currentMove,
  totalMoves,
  playing,
  onStepBack,
  onStepForward,
  onPlay,
  onPause,
  onJumpTo,
}: ReplayControlsProps) {
  return (
    <div className="flex flex-col items-center gap-3">
      <div className="flex items-center gap-3">
        <button
          onClick={() => onJumpTo(0)}
          disabled={currentMove === 0}
          className="px-3 py-2 bg-gray-700 hover:bg-gray-600 text-white rounded disabled:opacity-30"
        >
          ⏮
        </button>
        <button
          onClick={onStepBack}
          disabled={currentMove === 0}
          className="px-3 py-2 bg-gray-700 hover:bg-gray-600 text-white rounded disabled:opacity-30"
        >
          ◀
        </button>
        {playing ? (
          <button
            onClick={onPause}
            className="px-4 py-2 bg-yellow-600 hover:bg-yellow-500 text-white rounded"
          >
            ⏸
          </button>
        ) : (
          <button
            onClick={onPlay}
            disabled={currentMove >= totalMoves}
            className="px-4 py-2 bg-green-600 hover:bg-green-500 text-white rounded disabled:opacity-30"
          >
            ▶
          </button>
        )}
        <button
          onClick={onStepForward}
          disabled={currentMove >= totalMoves}
          className="px-3 py-2 bg-gray-700 hover:bg-gray-600 text-white rounded disabled:opacity-30"
        >
          ▶
        </button>
        <button
          onClick={() => onJumpTo(totalMoves)}
          disabled={currentMove >= totalMoves}
          className="px-3 py-2 bg-gray-700 hover:bg-gray-600 text-white rounded disabled:opacity-30"
        >
          ⏭
        </button>
      </div>

      <div className="flex items-center gap-3 text-gray-300">
        <span>Move {currentMove} / {totalMoves}</span>
        <input
          type="range"
          min={0}
          max={totalMoves}
          value={currentMove}
          onChange={(e) => onJumpTo(parseInt(e.target.value))}
          className="w-48"
        />
      </div>
    </div>
  );
}
