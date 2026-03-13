'use client';

import { useEffect, useState } from 'react';
import { api } from '@/lib/api';
import { NetworkArchitecture, WeightData, TrainingProgress } from '@/lib/types';

export default function NetworkGraph() {
  const [arch, setArch] = useState<NetworkArchitecture | null>(null);
  const [weights, setWeights] = useState<WeightData | null>(null);
  const [progress, setProgress] = useState<TrainingProgress | null>(null);
  const [activeTab, setActiveTab] = useState<'architecture' | 'weights' | 'progress'>('architecture');
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.getArchitecture().then(setArch).catch(() => {});
    api.getTrainingProgress().then(setProgress).catch(() => {});
  }, []);

  const loadWeights = async (version: number) => {
    try {
      const w = await api.getWeights(version);
      setWeights(w);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to load weights');
    }
  };

  return (
    <div className="w-full max-w-6xl space-y-6">
      {/* Tabs */}
      <div className="flex gap-2">
        {(['architecture', 'weights', 'progress'] as const).map(tab => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={`px-4 py-2 rounded-lg font-medium capitalize ${
              activeTab === tab
                ? 'bg-blue-600 text-white'
                : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
            }`}
          >
            {tab}
          </button>
        ))}
      </div>

      {error && <div className="text-red-400">{error}</div>}

      {/* Architecture Tab */}
      {activeTab === 'architecture' && arch && (
        <div className="space-y-4">
          <div className="grid grid-cols-3 gap-4">
            <div className="bg-gray-800 p-4 rounded-lg">
              <div className="text-gray-400 text-sm">Total Parameters</div>
              <div className="text-white text-2xl font-bold">{arch.total_params.toLocaleString()}</div>
            </div>
            <div className="bg-gray-800 p-4 rounded-lg">
              <div className="text-gray-400 text-sm">Trainable Parameters</div>
              <div className="text-white text-2xl font-bold">{arch.trainable_params.toLocaleString()}</div>
            </div>
            <div className="bg-gray-800 p-4 rounded-lg">
              <div className="text-gray-400 text-sm">Layers</div>
              <div className="text-white text-2xl font-bold">{arch.layers.length}</div>
            </div>
          </div>

          {/* Architecture Diagram */}
          <div className="bg-gray-800 rounded-lg p-6">
            <h3 className="text-lg font-semibold text-white mb-4">Network Architecture</h3>
            <div className="flex flex-col items-center gap-2">
              {arch.summary.map((block, i) => (
                <div key={i} className="flex flex-col items-center">
                  <div className="px-6 py-3 bg-blue-900 border border-blue-600 rounded-lg text-center min-w-64">
                    <div className="text-white font-medium">{block.block}</div>
                    <div className="text-blue-300 text-sm">{block.shape}</div>
                    <div className="text-gray-400 text-xs">{block.description}</div>
                  </div>
                  {i < arch.summary.length - 1 && (
                    <div className="text-blue-400 text-xl">↓</div>
                  )}
                </div>
              ))}
            </div>
          </div>

          {/* Layer Details */}
          <div className="bg-gray-800 rounded-lg p-6">
            <h3 className="text-lg font-semibold text-white mb-4">Layer Details</h3>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="text-gray-400 border-b border-gray-700">
                    <th className="text-left py-2 px-3">Name</th>
                    <th className="text-left py-2 px-3">Type</th>
                    <th className="text-right py-2 px-3">Parameters</th>
                    <th className="text-left py-2 px-3">Shape</th>
                  </tr>
                </thead>
                <tbody>
                  {arch.layers.filter(l => l.params > 0).map((layer, i) => (
                    <tr key={i} className="border-b border-gray-700/50 text-gray-300">
                      <td className="py-2 px-3 font-mono text-xs">{layer.name}</td>
                      <td className="py-2 px-3">{layer.type}</td>
                      <td className="py-2 px-3 text-right">{layer.params.toLocaleString()}</td>
                      <td className="py-2 px-3 font-mono text-xs">{layer.shape?.join(' x ') || '-'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* Weights Tab */}
      {activeTab === 'weights' && (
        <div className="space-y-4">
          <div className="flex gap-2">
            <button
              onClick={() => loadWeights(0)}
              className="px-4 py-2 bg-gray-700 hover:bg-gray-600 text-white rounded"
            >
              Load Current Weights
            </button>
          </div>

          {weights && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {weights.heatmaps.map((hm, i) => (
                <div key={i} className="bg-gray-800 rounded-lg p-4">
                  <h4 className="text-white font-medium text-sm mb-2">{hm.name}</h4>
                  <img
                    src={`data:image/png;base64,${hm.image}`}
                    alt={hm.name}
                    className="w-full rounded"
                  />
                  <div className="mt-2 grid grid-cols-4 gap-2 text-xs text-gray-400">
                    <span>Mean: {hm.stats.mean.toFixed(4)}</span>
                    <span>Std: {hm.stats.std.toFixed(4)}</span>
                    <span>Min: {hm.stats.min.toFixed(4)}</span>
                    <span>Max: {hm.stats.max.toFixed(4)}</span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Training Progress Tab */}
      {activeTab === 'progress' && progress && (
        <div className="space-y-4">
          <div className="bg-gray-800 rounded-lg p-6">
            <h3 className="text-lg font-semibold text-white mb-4">Training Loss Over Time</h3>
            {progress.total_iterations === 0 ? (
              <p className="text-gray-400">No training data yet. Start training to see progress.</p>
            ) : (
              <div className="space-y-4">
                {/* Simple text-based loss display */}
                <div className="grid grid-cols-1 gap-2">
                  {progress.iterations.map((it, i) => {
                    const maxLoss = Math.max(...(progress.total_losses.filter(l => l !== null) as number[]), 1);
                    const loss = progress.total_losses[i];
                    const width = loss !== null ? Math.min(100, (loss / maxLoss) * 100) : 0;
                    return (
                      <div key={i} className="flex items-center gap-3">
                        <span className="text-gray-400 text-sm w-16">It. {it}</span>
                        <div className="flex-1 bg-gray-700 rounded-full h-4 overflow-hidden">
                          <div
                            className="h-full bg-gradient-to-r from-blue-500 to-purple-500 rounded-full transition-all"
                            style={{ width: `${width}%` }}
                          />
                        </div>
                        <span className="text-gray-300 text-sm w-20 text-right">
                          {loss !== null ? loss.toFixed(4) : '-'}
                        </span>
                        {progress.promotions.includes(it) && (
                          <span className="text-green-400 text-xs">★</span>
                        )}
                      </div>
                    );
                  })}
                </div>

                {/* Summary */}
                <div className="flex gap-6 text-sm text-gray-400 mt-4">
                  <span>Total iterations: {progress.total_iterations}</span>
                  <span>Model promotions: {progress.promotions.length}</span>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
