import { render, screen, fireEvent } from '@testing-library/react';
import Board from '@/components/Board';

const emptyBoard = Array.from({ length: 6 }, () => Array(7).fill(0));

describe('Board', () => {
  it('renders a 6x7 grid of cells', () => {
    const { container } = render(
      <Board board={emptyBoard} allowedColumns={[0, 1, 2, 3, 4, 5, 6]} onColumnClick={() => {}} />
    );
    // 42 cells (each is a .rounded-full inside a cell div)
    const cells = container.querySelectorAll('.rounded-full');
    expect(cells).toHaveLength(42);
  });

  it('renders 7 column indicators', () => {
    const { container } = render(
      <Board board={emptyBoard} allowedColumns={[0, 1, 2, 3, 4, 5, 6]} onColumnClick={() => {}} />
    );
    const indicators = screen.getAllByText('▼');
    expect(indicators).toHaveLength(7);
  });

  it('calls onColumnClick when a column indicator is clicked', () => {
    const handleClick = jest.fn();
    render(
      <Board board={emptyBoard} allowedColumns={[0, 1, 2, 3, 4, 5, 6]} onColumnClick={handleClick} />
    );
    const indicators = screen.getAllByText('▼');
    fireEvent.click(indicators[3]);
    expect(handleClick).toHaveBeenCalledWith(3);
  });

  it('does not call onColumnClick for unavailable columns', () => {
    const handleClick = jest.fn();
    render(
      <Board board={emptyBoard} allowedColumns={[1, 2, 3, 4, 5, 6]} onColumnClick={handleClick} />
    );
    const indicators = screen.getAllByText('▼');
    fireEvent.click(indicators[0]); // column 0 is not allowed
    expect(handleClick).not.toHaveBeenCalled();
  });

  it('does not call onColumnClick when disabled', () => {
    const handleClick = jest.fn();
    render(
      <Board board={emptyBoard} allowedColumns={[0, 1, 2, 3, 4, 5, 6]} onColumnClick={handleClick} disabled />
    );
    const indicators = screen.getAllByText('▼');
    fireEvent.click(indicators[3]);
    expect(handleClick).not.toHaveBeenCalled();
  });

  it('renders player pieces correctly', () => {
    const board = emptyBoard.map(row => [...row]);
    board[5][3] = 1; // player 1 at bottom, col 3
    board[4][3] = 2; // player 2 above it

    const { container } = render(
      <Board board={board} allowedColumns={[0, 1, 2, 3, 4, 5, 6]} onColumnClick={() => {}} />
    );
    const cells = container.querySelectorAll('.rounded-full');
    // Row 5, col 3 = index 38 (5*7 + 3)
    expect(cells[38]).toHaveClass('bg-red-500');
    // Row 4, col 3 = index 31 (4*7 + 3)
    expect(cells[31]).toHaveClass('bg-yellow-400');
  });
});
