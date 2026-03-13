import Link from 'next/link';

export default function Home() {
  return (
    <div className="flex flex-col items-center justify-center min-h-[60vh] gap-8">
      <h1 className="text-5xl font-bold text-white">Connect 4 AI</h1>
      <p className="text-gray-400 text-lg max-w-lg text-center">
        Play Connect 4 against another human or challenge an AI trained with
        deep reinforcement learning (AlphaZero-style).
      </p>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-6 mt-4">
        <Link
          href="/play"
          className="p-8 bg-blue-600 hover:bg-blue-500 rounded-2xl text-center shadow-xl transition-all hover:scale-105"
        >
          <div className="text-4xl mb-3">🎮</div>
          <div className="text-white text-xl font-bold">Play Game</div>
          <div className="text-blue-200 text-sm mt-2">Human vs Human or vs AI</div>
        </Link>

        <Link
          href="/replay"
          className="p-8 bg-gray-700 hover:bg-gray-600 rounded-2xl text-center shadow-xl transition-all hover:scale-105"
        >
          <div className="text-4xl mb-3">📼</div>
          <div className="text-white text-xl font-bold">Replay Games</div>
          <div className="text-gray-300 text-sm mt-2">Watch saved games move-by-move</div>
        </Link>

        <Link
          href="/training"
          className="p-8 bg-purple-700 hover:bg-purple-600 rounded-2xl text-center shadow-xl transition-all hover:scale-105"
        >
          <div className="text-4xl mb-3">🧠</div>
          <div className="text-white text-xl font-bold">Training</div>
          <div className="text-purple-200 text-sm mt-2">Train the AI via self-play</div>
        </Link>

        <Link
          href="/visualization"
          className="p-8 bg-emerald-700 hover:bg-emerald-600 rounded-2xl text-center shadow-xl transition-all hover:scale-105"
        >
          <div className="text-4xl mb-3">📊</div>
          <div className="text-white text-xl font-bold">Visualization</div>
          <div className="text-emerald-200 text-sm mt-2">Explore network architecture & weights</div>
        </Link>
      </div>
    </div>
  );
}
