import { render, screen, fireEvent } from '@testing-library/react';
import GameControls from '@/components/GameControls';
import { GameState } from '@/lib/types';

const makeGame = (overrides: Partial<GameState> = {}): GameState => ({
  id: 'test-game',
  board: Array.from({ length: 6 }, () => Array(7).fill(0)),
  current_player: 1,
  allowed_columns: [0, 1, 2, 3, 4, 5, 6],
  is_end_game: false,
  winner: 0,
  mode: 'human_vs_human',
  status: 'in_progress',
  move_count: 0,
  ...overrides,
});

describe('GameControls', () => {
  it('shows current player turn', () => {
    render(<GameControls game={makeGame()} aiThinking={false} onNewGame={() => {}} />);
    expect(screen.getByText("Player 1 (Red)'s Turn")).toBeInTheDocument();
  });

  it('shows player 2 turn when current_player is 2', () => {
    render(<GameControls game={makeGame({ current_player: 2 })} aiThinking={false} onNewGame={() => {}} />);
    expect(screen.getByText("Player 2 (Yellow)'s Turn")).toBeInTheDocument();
  });

  it('shows player 1 wins message', () => {
    render(
      <GameControls game={makeGame({ is_end_game: true, winner: 1 })} aiThinking={false} onNewGame={() => {}} />
    );
    expect(screen.getByText('Player 1 (Red) Wins!')).toBeInTheDocument();
  });

  it('shows player 2 wins message', () => {
    render(
      <GameControls game={makeGame({ is_end_game: true, winner: 2 })} aiThinking={false} onNewGame={() => {}} />
    );
    expect(screen.getByText('Player 2 (Yellow) Wins!')).toBeInTheDocument();
  });

  it('shows draw message', () => {
    render(
      <GameControls game={makeGame({ is_end_game: true, winner: 0 })} aiThinking={false} onNewGame={() => {}} />
    );
    expect(screen.getByText("It's a Draw!")).toBeInTheDocument();
  });

  it('shows AI thinking message', () => {
    render(
      <GameControls game={makeGame({ mode: 'human_vs_ai' })} aiThinking={true} onNewGame={() => {}} />
    );
    expect(screen.getByText('AI is thinking...')).toBeInTheDocument();
    expect(screen.getByText('AI analyzing position...')).toBeInTheDocument();
  });

  it('shows move count', () => {
    render(<GameControls game={makeGame({ move_count: 5 })} aiThinking={false} onNewGame={() => {}} />);
    expect(screen.getByText('Moves: 5')).toBeInTheDocument();
  });

  it('shows game mode', () => {
    render(<GameControls game={makeGame({ mode: 'human_vs_ai' })} aiThinking={false} onNewGame={() => {}} />);
    expect(screen.getByText('Mode: vs AI')).toBeInTheDocument();
  });

  it('calls onNewGame when New Game is clicked', () => {
    const handleNewGame = jest.fn();
    render(<GameControls game={makeGame()} aiThinking={false} onNewGame={handleNewGame} />);
    fireEvent.click(screen.getByText('New Game'));
    expect(handleNewGame).toHaveBeenCalledTimes(1);
  });
});
