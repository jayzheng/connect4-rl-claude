import { render, screen, fireEvent } from '@testing-library/react';
import ReplayControls from '@/components/ReplayControls';

describe('ReplayControls', () => {
  const defaultProps = {
    currentMove: 5,
    totalMoves: 20,
    playing: false,
    onPlay: jest.fn(),
    onPause: jest.fn(),
    onStepForward: jest.fn(),
    onStepBack: jest.fn(),
    onJumpTo: jest.fn(),
  };

  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('displays current move and total moves', () => {
    render(<ReplayControls {...defaultProps} />);
    expect(screen.getByText('Move 5 / 20')).toBeInTheDocument();
  });

  it('renders 5 control buttons', () => {
    render(<ReplayControls {...defaultProps} playing={false} />);
    const buttons = screen.getAllByRole('button');
    expect(buttons).toHaveLength(5);
  });

  it('shows pause button when playing', () => {
    render(<ReplayControls {...defaultProps} playing={true} />);
    expect(screen.getByText('⏸')).toBeInTheDocument();
  });

  it('calls onPause when pause button is clicked', () => {
    render(<ReplayControls {...defaultProps} playing={true} />);
    fireEvent.click(screen.getByText('⏸'));
    expect(defaultProps.onPause).toHaveBeenCalledTimes(1);
  });

  it('calls onStepBack when back button is clicked', () => {
    render(<ReplayControls {...defaultProps} />);
    fireEvent.click(screen.getByText('◀'));
    expect(defaultProps.onStepBack).toHaveBeenCalledTimes(1);
  });

  it('calls onJumpTo(0) when jump-to-start button is clicked', () => {
    render(<ReplayControls {...defaultProps} />);
    fireEvent.click(screen.getByText('⏮'));
    expect(defaultProps.onJumpTo).toHaveBeenCalledWith(0);
  });

  it('calls onJumpTo(totalMoves) when jump-to-end button is clicked', () => {
    render(<ReplayControls {...defaultProps} />);
    fireEvent.click(screen.getByText('⏭'));
    expect(defaultProps.onJumpTo).toHaveBeenCalledWith(20);
  });

  it('renders a range slider', () => {
    render(<ReplayControls {...defaultProps} />);
    const slider = screen.getByRole('slider');
    expect(slider).toHaveValue('5');
  });

  it('disables back buttons at move 0', () => {
    render(<ReplayControls {...defaultProps} currentMove={0} />);
    const jumpToStart = screen.getByText('⏮').closest('button')!;
    const stepBack = screen.getByText('◀').closest('button')!;
    expect(jumpToStart).toBeDisabled();
    expect(stepBack).toBeDisabled();
  });

  it('disables forward buttons at last move', () => {
    render(<ReplayControls {...defaultProps} currentMove={20} />);
    const jumpToEnd = screen.getByText('⏭').closest('button')!;
    expect(jumpToEnd).toBeDisabled();
  });
});
