'use client';

import { useEffect, useState } from 'react';
import { api } from '@/lib/api';
import { TrainingStatus as TrainingStatusType, TrainingRecord } from '@/lib/types';

export default function TrainingStatus() {
  const [status, setStatus] = useState<TrainingStatusType | null>(null);
  const [history, setHistory] = useState<TrainingRecord[]>([]);
  const [error, setError] = useState<string | null>(null);

  const fetchData = async () => {
    try {
      const [s, h] = await Promise.all([
        api.getTrainingStatus(),
        api.getTrainingHistory(),
      ]);
      setStatus(s);
      setHistory(h);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to fetch training data');
    }
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 3000);
    return () => clearInterval(interval);
  }, []);

  const handleStart = async () => {
    try {
      await api.startTraining();
      fetchData();
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to start training');
    }
  };

  const handleStop = async () => {
    try {
      await api.stopTraining();
      fetchData();
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to stop training');
    }
  };

  if (!status) return <div className="text-gray-400">Loading...</div>;

  return (
    <div className="w-full max-w-4xl space-y-6">
      {/* Controls */}
      <div className="flex items-center gap-4">
        <button
          onClick={handleStart}
          disabled={status.is_running}
          className="px-6 py-2 bg-green-600 hover:bg-green-500 text-white rounded-lg disabled:opacity-50"
        >
          Start Training
        </button>
        <button
          onClick={handleStop}
          disabled={!status.is_running}
          className="px-6 py-2 bg-red-600 hover:bg-red-500 text-white rounded-lg disabled:opacity-50"
        >
          Stop Training
        </button>
        <div className={`px-3 py-1 rounded-full text-sm font-medium ${
          status.is_running ? 'bg-green-900 text-green-300' : 'bg-gray-700 text-gray-300'
        }`}>
          {status.is_running ? 'Running' : 'Stopped'}
        </div>
      </div>

      {error && <div className="text-red-400">{error}</div>}

      {/* Status Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <StatusCard label="Iteration" value={status.iteration} />
        <StatusCard label="Phase" value={status.phase} />
        <StatusCard label="Memory Size" value={status.memory_size.toLocaleString()} />
        <StatusCard label="Best Model" value={`v${status.best_model_version}`} />
      </div>

      {/* Training History */}
      {history.length > 0 && (
        <div>
          <h3 className="text-lg font-semibold text-white mb-3">Training History</h3>
          <div className="space-y-2 max-h-96 overflow-y-auto">
            {history.map((record, i) => (
              <div key={i} className="p-3 bg-gray-800 rounded-lg text-sm">
                <div className="flex justify-between">
                  <span className="text-white font-medium">Iteration {record.iteration}</span>
                  <span className="text-gray-400">{new Date(record.timestamp).toLocaleTimeString()}</span>
                </div>
                <div className="flex gap-4 mt-1 text-gray-400">
                  {record.losses && record.losses.length > 0 && (
                    <span>Loss: {record.losses[record.losses.length - 1].total_loss.toFixed(4)}</span>
                  )}
                  {record.evaluation && (
                    <>
                      <span>W/L/D: {record.evaluation.current_wins}/{record.evaluation.best_wins}/{record.evaluation.draws}</span>
                      {record.evaluation.promoted && (
                        <span className="text-green-400 font-medium">Promoted!</span>
                      )}
                    </>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function StatusCard({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="bg-gray-800 rounded-lg p-4">
      <div className="text-gray-400 text-sm">{label}</div>
      <div className="text-white text-xl font-bold mt-1">{value}</div>
    </div>
  );
}
