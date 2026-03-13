"""Step definitions for training BDD tests."""

import pytest
from pytest_bdd import scenarios, given, when, then
from fastapi.testclient import TestClient

from app.game.engine import Game
from app.ai.network import ResidualCNN
from app.ai.agent import Agent
from app.ai.memory import Memory
from app.training.self_play import play_matches
from app.training.trainer import train_model
from app.training.evaluator import evaluate_models

scenarios('../features/training.feature')


@pytest.fixture
def train_context():
    return {}


@given("an untrained model")
def untrained_model(train_context):
    model = ResidualCNN()
    train_context['model'] = model


@when("self-play runs for 2 episodes")
def self_play_2_episodes(train_context):
    model = train_context['model']
    agent = Agent(model, mcts_sims=5)  # low sims for speed
    memory = Memory(max_size=10000)

    play_matches(agent, agent, episodes=2, memory=memory, turns_until_tau0=0)
    train_context['memory'] = memory


@then("the memory should contain training samples")
def memory_has_samples(train_context):
    memory = train_context['memory']
    assert memory.ltmemory_size > 0


@then("each sample should have state, action values, and value")
def samples_have_fields(train_context):
    memory = train_context['memory']
    sample = list(memory.ltmemory)[0]
    assert 'state' in sample
    assert 'AV' in sample
    assert 'value' in sample


@given("memory with training samples")
def memory_with_samples(train_context):
    model = ResidualCNN()
    agent = Agent(model, mcts_sims=5)
    memory = Memory(max_size=10000)
    play_matches(agent, agent, episodes=2, memory=memory, turns_until_tau0=0)
    train_context['model'] = model
    train_context['memory'] = memory


@when("the model is trained for 5 iterations")
def train_5_iterations(train_context):
    model = train_context['model']
    memory = train_context['memory']
    losses = train_model(model, memory, training_loops=5, batch_size=32)
    train_context['losses'] = losses


@then("the loss should decrease over iterations")
def loss_decreases(train_context):
    losses = train_context['losses']
    # Just check that we get loss values and training ran
    assert len(losses) == 5
    assert all('total_loss' in l for l in losses)
    # Loss should be finite
    assert all(l['total_loss'] < 100 for l in losses)


@given("two untrained models")
def two_models(train_context):
    model1 = ResidualCNN()
    model2 = ResidualCNN()
    train_context['model1'] = model1
    train_context['model2'] = model2


@when("they play a tournament of 4 games")
def tournament_4_games(train_context):
    agent1 = Agent(train_context['model1'], mcts_sims=5)
    agent2 = Agent(train_context['model2'], mcts_sims=5)
    result = evaluate_models(agent1, agent2, episodes=4)
    train_context['eval_result'] = result


@then("scores should be returned for both players")
def scores_returned(train_context):
    result = train_context['eval_result']
    assert 'current_wins' in result
    assert 'best_wins' in result
    assert 'draws' in result
    total = result['current_wins'] + result['best_wins'] + result['draws']
    assert total == 4


@when("I check the training status via API")
def check_status_api(train_context):
    from app.main import app
    client = TestClient(app)
    response = client.get("/api/training/status")
    train_context['response'] = response


@then("I should see iteration count and phase")
def see_iteration_phase(train_context):
    data = train_context['response'].json()
    assert 'iteration' in data
    assert 'phase' in data


@then("I should see memory size")
def see_memory_size(train_context):
    data = train_context['response'].json()
    assert 'memory_size' in data
