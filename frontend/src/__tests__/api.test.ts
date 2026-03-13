import { api } from '@/lib/api';

// Mock global fetch
const mockFetch = jest.fn();
global.fetch = mockFetch;

beforeEach(() => {
  mockFetch.mockReset();
});

describe('API client', () => {
  describe('createGame', () => {
    it('sends POST request with mode', async () => {
      const mockGame = {
        id: 'game-1',
        board: Array.from({ length: 6 }, () => Array(7).fill(0)),
        current_player: 1,
        allowed_columns: [0, 1, 2, 3, 4, 5, 6],
        is_end_game: false,
        winner: 0,
        mode: 'human_vs_human',
        status: 'in_progress',
        move_count: 0,
      };

      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: () => Promise.resolve(mockGame),
      });

      const result = await api.createGame('human_vs_human');
      expect(mockFetch).toHaveBeenCalledWith(
        'http://localhost:8000/api/game/new',
        expect.objectContaining({
          method: 'POST',
          body: JSON.stringify({ mode: 'human_vs_human' }),
        })
      );
      expect(result.id).toBe('game-1');
    });
  });

  describe('makeMove', () => {
    it('sends POST request with column', async () => {
      const mockState = {
        id: 'game-1',
        board: Array.from({ length: 6 }, () => Array(7).fill(0)),
        current_player: 2,
        allowed_columns: [0, 1, 2, 3, 4, 5, 6],
        is_end_game: false,
        winner: 0,
        mode: 'human_vs_human',
        status: 'in_progress',
        move_count: 1,
      };

      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: () => Promise.resolve(mockState),
      });

      const result = await api.makeMove('game-1', 3);
      expect(mockFetch).toHaveBeenCalledWith(
        'http://localhost:8000/api/game/game-1/move',
        expect.objectContaining({
          method: 'POST',
          body: JSON.stringify({ column: 3 }),
        })
      );
      expect(result.move_count).toBe(1);
    });
  });

  describe('getAIMove', () => {
    it('sends board state and player turn', async () => {
      const mockResponse = {
        column: 3,
        action: 38,
        value: 0.1,
        policy: Array(42).fill(0),
      };

      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: () => Promise.resolve(mockResponse),
      });

      const board = Array.from({ length: 6 }, () => Array(7).fill(0));
      const result = await api.getAIMove(board, -1);
      expect(mockFetch).toHaveBeenCalledWith(
        'http://localhost:8000/api/ai/move',
        expect.objectContaining({
          method: 'POST',
          body: JSON.stringify({ board, player_turn: -1 }),
        })
      );
      expect(result.column).toBe(3);
    });
  });

  describe('error handling', () => {
    it('throws on non-ok response', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: false,
        status: 400,
        json: () => Promise.resolve({ detail: 'Column is full' }),
      });

      await expect(api.makeMove('game-1', 3)).rejects.toThrow('Column is full');
    });

    it('uses statusText as fallback error', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: false,
        status: 500,
        statusText: 'Internal Server Error',
        json: () => Promise.reject(new Error('parse error')),
      });

      await expect(api.getGame('game-1')).rejects.toThrow('Internal Server Error');
    });
  });

  describe('getTrainingStatus', () => {
    it('fetches training status', async () => {
      const mockStatus = {
        iteration: 5,
        phase: 'self_play',
        memory_size: 1500,
        best_model_version: 2,
        total_self_play_games: 150,
        last_update: '2025-01-01T00:00:00',
        is_running: true,
      };

      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: () => Promise.resolve(mockStatus),
      });

      const result = await api.getTrainingStatus();
      expect(result.iteration).toBe(5);
      expect(result.is_running).toBe(true);
    });
  });
});
