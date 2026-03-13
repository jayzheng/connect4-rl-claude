"""Tournament evaluation between models."""

from app.ai.agent import Agent
from app.training.self_play import play_matches
from app.config import EVAL_EPISODES, SCORING_THRESHOLD


def evaluate_models(current_agent: Agent, best_agent: Agent,
                    episodes: int = EVAL_EPISODES,
                    threshold: float = SCORING_THRESHOLD) -> dict:
    """Run a tournament between current and best models.

    Returns dict with scores, whether current should be promoted, and details.
    """
    results = play_matches(
        current_agent, best_agent,
        episodes=episodes,
        memory=None,
        turns_until_tau0=0,  # always exploit during evaluation
    )

    current_wins = results['scores']['player1']
    best_wins = results['scores']['player2']
    draws = results['scores']['draws']

    # Promotion check: current needs to win > threshold * best's wins
    promoted = False
    if best_wins == 0:
        promoted = current_wins > 0
    else:
        promoted = current_wins > best_wins * threshold

    return {
        'current_wins': current_wins,
        'best_wins': best_wins,
        'draws': draws,
        'promoted': promoted,
        'threshold': threshold,
        'games': results['games'],
    }
