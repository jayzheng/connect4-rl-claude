Feature: Training Pipeline
  As a developer
  I want the AlphaZero training pipeline to work
  So that the AI can improve through self-play

  Scenario: Self-play generates training data
    Given an untrained model
    When self-play runs for 2 episodes
    Then the memory should contain training samples
    And each sample should have state, action values, and value

  Scenario: Training reduces loss on training data
    Given memory with training samples
    When the model is trained for 5 iterations
    Then the loss should decrease over iterations

  Scenario: Model evaluation produces tournament results
    Given two untrained models
    When they play a tournament of 4 games
    Then scores should be returned for both players

  Scenario: Training pipeline status is trackable
    When I check the training status via API
    Then I should see iteration count and phase
    And I should see memory size
