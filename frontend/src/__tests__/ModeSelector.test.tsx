import { render, screen, fireEvent } from '@testing-library/react';
import ModeSelector from '@/components/ModeSelector';

describe('ModeSelector', () => {
  it('renders mode selection heading', () => {
    render(<ModeSelector onSelect={() => {}} />);
    expect(screen.getByText('Select Game Mode')).toBeInTheDocument();
  });

  it('renders Human vs Human button', () => {
    render(<ModeSelector onSelect={() => {}} />);
    expect(screen.getByText('Human vs Human')).toBeInTheDocument();
  });

  it('renders Human vs AI button', () => {
    render(<ModeSelector onSelect={() => {}} />);
    expect(screen.getByText('Human vs AI')).toBeInTheDocument();
  });

  it('calls onSelect with human_vs_human when clicked', () => {
    const handleSelect = jest.fn();
    render(<ModeSelector onSelect={handleSelect} />);
    fireEvent.click(screen.getByText('Human vs Human'));
    expect(handleSelect).toHaveBeenCalledWith('human_vs_human');
  });

  it('calls onSelect with human_vs_ai when clicked', () => {
    const handleSelect = jest.fn();
    render(<ModeSelector onSelect={handleSelect} />);
    fireEvent.click(screen.getByText('Human vs AI'));
    expect(handleSelect).toHaveBeenCalledWith('human_vs_ai');
  });

  it('disables buttons when loading', () => {
    render(<ModeSelector onSelect={() => {}} loading />);
    const hvhButton = screen.getByText('Human vs Human').closest('button')!;
    const hvaButton = screen.getByText('Human vs AI').closest('button')!;
    expect(hvhButton).toBeDisabled();
    expect(hvaButton).toBeDisabled();
  });
});
