'use client';

import TrainingStatus from '@/components/TrainingStatus';

export default function TrainingPage() {
  return (
    <div className="flex flex-col items-center gap-8">
      <h1 className="text-3xl font-bold text-white">AI Training</h1>
      <p className="text-gray-400 max-w-lg text-center">
        Train the AI through self-play using the AlphaZero algorithm.
        The model improves by playing against itself and learning from the outcomes.
      </p>
      <TrainingStatus />
    </div>
  );
}
