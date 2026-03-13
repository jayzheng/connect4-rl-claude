'use client';

import NetworkGraph from '@/components/NetworkGraph';

export default function VisualizationPage() {
  return (
    <div className="flex flex-col items-center gap-8">
      <h1 className="text-3xl font-bold text-white">Network Visualization</h1>
      <p className="text-gray-400 max-w-lg text-center">
        Explore the neural network architecture, examine weight distributions,
        and track training progress over time.
      </p>
      <NetworkGraph />
    </div>
  );
}
