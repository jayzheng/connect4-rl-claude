import { render, screen, fireEvent } from '@testing-library/react';
import Cell from '@/components/Cell';

describe('Cell', () => {
  it('renders an empty cell', () => {
    const { container } = render(<Cell value={0} />);
    const inner = container.querySelector('.rounded-full');
    expect(inner).toHaveClass('bg-white');
  });

  it('renders a player 1 (red) cell', () => {
    const { container } = render(<Cell value={1} />);
    const inner = container.querySelector('.rounded-full');
    expect(inner).toHaveClass('bg-red-500');
  });

  it('renders a player 2 (yellow) cell', () => {
    const { container } = render(<Cell value={2} />);
    const inner = container.querySelector('.rounded-full');
    expect(inner).toHaveClass('bg-yellow-400');
  });

  it('calls onClick when clicked', () => {
    const handleClick = jest.fn();
    const { container } = render(<Cell value={0} onClick={handleClick} />);
    const outer = container.firstElementChild!;
    fireEvent.click(outer);
    expect(handleClick).toHaveBeenCalledTimes(1);
  });

  it('shows winning ring when isWinning is true', () => {
    const { container } = render(<Cell value={1} isWinning />);
    const inner = container.querySelector('.rounded-full');
    expect(inner).toHaveClass('ring-4');
  });

  it('applies bounce animation when animate is true', () => {
    const { container } = render(<Cell value={1} animate />);
    const inner = container.querySelector('.rounded-full');
    expect(inner).toHaveClass('animate-bounce');
  });
});
