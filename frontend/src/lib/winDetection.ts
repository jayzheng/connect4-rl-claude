/** Find the 4 cells that form the winning line on the board. */
export interface WinCell {
  row: number;
  col: number;
}

const ROWS = 6;
const COLS = 7;

export function findWinningCells(board: number[][]): WinCell[] {
  // Check all possible 4-in-a-row lines
  for (let row = 0; row < ROWS; row++) {
    for (let col = 0; col < COLS; col++) {
      const player = board[row][col];
      if (player === 0) continue;

      // Horizontal →
      if (col + 3 < COLS) {
        if (
          board[row][col + 1] === player &&
          board[row][col + 2] === player &&
          board[row][col + 3] === player
        ) {
          return [
            { row, col },
            { row, col: col + 1 },
            { row, col: col + 2 },
            { row, col: col + 3 },
          ];
        }
      }

      // Vertical ↓
      if (row + 3 < ROWS) {
        if (
          board[row + 1][col] === player &&
          board[row + 2][col] === player &&
          board[row + 3][col] === player
        ) {
          return [
            { row, col },
            { row: row + 1, col },
            { row: row + 2, col },
            { row: row + 3, col },
          ];
        }
      }

      // Diagonal ↘
      if (row + 3 < ROWS && col + 3 < COLS) {
        if (
          board[row + 1][col + 1] === player &&
          board[row + 2][col + 2] === player &&
          board[row + 3][col + 3] === player
        ) {
          return [
            { row, col },
            { row: row + 1, col: col + 1 },
            { row: row + 2, col: col + 2 },
            { row: row + 3, col: col + 3 },
          ];
        }
      }

      // Diagonal ↙
      if (row + 3 < ROWS && col - 3 >= 0) {
        if (
          board[row + 1][col - 1] === player &&
          board[row + 2][col - 2] === player &&
          board[row + 3][col - 3] === player
        ) {
          return [
            { row, col },
            { row: row + 1, col: col - 1 },
            { row: row + 2, col: col - 2 },
            { row: row + 3, col: col - 3 },
          ];
        }
      }
    }
  }

  return [];
}
