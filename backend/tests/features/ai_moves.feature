Feature: AI Move Selection
  As a player
  I want to play against an AI opponent
  So that I can enjoy single-player Connect 4

  Scenario: Untrained AI makes a valid move
    Given an untrained AI agent
    And a new game state
    When the AI selects a move
    Then the move should be a valid column
    And a policy distribution should be returned

  Scenario: AI blocks an obvious winning move
    Given a trained AI agent
    And a board where the opponent has 3 in a row
    When the AI selects a move
    Then the move should block the opponent's winning column

  Scenario: AI move returns expected response format
    Given an untrained AI agent
    And a new game state
    When the AI move endpoint is called via API
    Then the response should contain column, action, value, and policy fields

  Scenario: AI cannot move on finished game
    Given a game that is already won
    When the AI move endpoint is called via API
    Then an error response should be returned
