const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

async function fetchApi<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(error.detail || `API error: ${res.status}`);
  }
  return res.json();
}

// Game endpoints
export const api = {
  createGame: (mode: string) =>
    fetchApi<import('./types').GameState>('/api/game/new', {
      method: 'POST',
      body: JSON.stringify({ mode }),
    }),

  getGame: (id: string) =>
    fetchApi<import('./types').GameState>(`/api/game/${id}`),

  makeMove: (id: string, column: number) =>
    fetchApi<import('./types').GameState>(`/api/game/${id}/move`, {
      method: 'POST',
      body: JSON.stringify({ column }),
    }),

  getGameHistory: (skip = 0, limit = 20) =>
    fetchApi<import('./types').GameHistoryItem[]>(`/api/game/history/list?skip=${skip}&limit=${limit}`),

  getReplay: (id: string) =>
    fetchApi<import('./types').ReplayData>(`/api/game/${id}/replay`),

  // AI endpoints
  getAIMove: (board: number[][], playerTurn: number) =>
    fetchApi<import('./types').AIMoveResponse>('/api/ai/move', {
      method: 'POST',
      body: JSON.stringify({ board, player_turn: playerTurn }),
    }),

  // Training endpoints
  startTraining: () =>
    fetchApi<{ message: string }>('/api/training/start', { method: 'POST' }),

  stopTraining: () =>
    fetchApi<{ message: string }>('/api/training/stop', { method: 'POST' }),

  getTrainingStatus: () =>
    fetchApi<import('./types').TrainingStatus>('/api/training/status'),

  getTrainingHistory: () =>
    fetchApi<import('./types').TrainingRecord[]>('/api/training/history'),

  // Visualization endpoints
  getArchitecture: () =>
    fetchApi<import('./types').NetworkArchitecture>('/api/viz/architecture'),

  getWeights: (version: number) =>
    fetchApi<import('./types').WeightData>(`/api/viz/weights/${version}`),

  getTrainingProgress: () =>
    fetchApi<import('./types').TrainingProgress>('/api/viz/training-progress'),
};
