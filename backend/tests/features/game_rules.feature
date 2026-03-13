Feature: Connect 4 Game Rules
  As a player
  I want the game to enforce Connect 4 rules
  So that the game is played correctly

  Scenario: New game starts with empty board
    Given a new game
    Then the board should be empty
    And it should be player 1's turn
    And all 7 columns should be available

  Scenario: Player drops a piece into a column
    Given a new game
    When player 1 drops a piece in column 3
    Then the piece should land in the bottom row of column 3
    And it should be player 2's turn

  Scenario: Pieces stack up in a column
    Given a new game
    When player 1 drops a piece in column 3
    And player 2 drops a piece in column 3
    Then there should be 2 pieces in column 3
    And the bottom piece should be player 1's

  Scenario: Full column is not available
    Given a new game
    When column 0 is filled with 6 pieces
    Then column 0 should not be in allowed columns

  Scenario: Player wins with horizontal four
    Given a new game
    When player 1 plays columns 0, 1, 2, 3 on the bottom row
    Then the game should be over
    And player 1 should be the winner

  Scenario: Player wins with vertical four
    Given a new game
    When player 1 stacks 4 pieces in column 0
    Then the game should be over
    And player 1 should be the winner

  Scenario: Player wins with diagonal four
    Given a new game
    When player 1 has a diagonal win from bottom-left to top-right
    Then the game should be over
    And player 1 should be the winner

  Scenario: Game ends in a draw when board is full
    Given a board that is completely full with no winner
    Then the game should be over
    And there should be no winner
