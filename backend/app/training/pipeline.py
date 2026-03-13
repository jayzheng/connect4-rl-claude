"""Full AlphaZero training pipeline orchestrator."""

import threading
import time
import copy
import logging
from datetime import datetime

from app.game.engine import Game
from app.ai.network import ResidualCNN, save_model, load_model, get_latest_model_version
from app.ai.agent import Agent
from app.ai.memory import Memory
from app.training.self_play import play_matches
from app.training.trainer import train_model
from app.training.evaluator import evaluate_models
from app.config import EPISODES, MEMORY_SIZE, TURNS_UNTIL_TAU0

logger = logging.getLogger(__name__)


class TrainingPipeline:
    """Manages the AlphaZero training loop."""

    def __init__(self):
        self.is_running = False
        self.should_stop = False
        self.status = {
            'iteration': 0,
            'phase': 'idle',
            'memory_size': 0,
            'best_model_version': 0,
            'total_self_play_games': 0,
            'last_update': None,
        }
        self.history: list[dict] = []
        self.weight_snapshots: list[dict] = []
        self._thread: threading.Thread | None = None
        self.memory = Memory(MEMORY_SIZE)

        # Initialize models — load from disk if a trained model exists
        latest_version = get_latest_model_version("best")
        if latest_version >= 0:
            logger.info(f"Loading saved best model version {latest_version}")
            self.best_model = load_model("best", latest_version)
            self.best_version = latest_version
            self.status['best_model_version'] = latest_version
        else:
            self.best_model = ResidualCNN()
            self.best_version = 0
        self.current_model = ResidualCNN()
        self.current_model.load_state_dict(self.best_model.state_dict())

    def start(self):
        """Start training in a background thread."""
        if self.is_running:
            return False
        self.should_stop = False
        self.is_running = True
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()
        return True

    def stop(self):
        """Signal the training loop to stop."""
        self.should_stop = True

    def _run_loop(self):
        """Main training loop."""
        try:
            while not self.should_stop:
                iteration = self.status['iteration'] + 1
                self.status['iteration'] = iteration
                logger.info(f"Training iteration {iteration}")

                # Phase 1: Self-play
                self.status['phase'] = 'self_play'
                self.status['last_update'] = datetime.utcnow().isoformat()

                best_agent = Agent(self.best_model)
                results = play_matches(
                    best_agent, best_agent,
                    episodes=EPISODES,
                    memory=self.memory,
                    turns_until_tau0=TURNS_UNTIL_TAU0,
                )
                self.status['total_self_play_games'] += EPISODES
                self.status['memory_size'] = self.memory.ltmemory_size

                if self.should_stop:
                    break

                # Phase 2: Retrain (only when memory has enough data)
                if self.memory.ltmemory_size >= EPISODES:
                    self.status['phase'] = 'training'
                    self.status['last_update'] = datetime.utcnow().isoformat()

                    loss_history = train_model(self.current_model, self.memory)

                    # Save weight snapshot for visualization
                    snapshot = {
                        'iteration': iteration,
                        'losses': loss_history,
                        'timestamp': datetime.utcnow().isoformat(),
                    }
                    self.weight_snapshots.append(snapshot)

                    if self.should_stop:
                        break

                    # Phase 3: Evaluate
                    self.status['phase'] = 'evaluation'
                    self.status['last_update'] = datetime.utcnow().isoformat()

                    current_agent = Agent(self.current_model)
                    best_agent = Agent(self.best_model)
                    eval_result = evaluate_models(current_agent, best_agent)

                    record = {
                        'iteration': iteration,
                        'self_play_games': EPISODES,
                        'memory_size': self.memory.ltmemory_size,
                        'losses': loss_history,
                        'evaluation': {
                            'current_wins': eval_result['current_wins'],
                            'best_wins': eval_result['best_wins'],
                            'draws': eval_result['draws'],
                            'promoted': eval_result['promoted'],
                        },
                        'timestamp': datetime.utcnow().isoformat(),
                    }

                    if eval_result['promoted']:
                        self.best_version += 1
                        self.best_model.load_state_dict(
                            self.current_model.state_dict()
                        )
                        save_model(self.best_model, "best", self.best_version)
                        record['new_best_version'] = self.best_version
                        self.status['best_model_version'] = self.best_version
                        logger.info(f"Model promoted to version {self.best_version}")
                    else:
                        # Reset current to best
                        self.current_model.load_state_dict(
                            self.best_model.state_dict()
                        )

                    self.history.append(record)

                self.status['phase'] = 'idle'
                self.status['last_update'] = datetime.utcnow().isoformat()

        except Exception as e:
            logger.exception(f"Training error: {e}")
            self.status['phase'] = f'error: {str(e)}'
        finally:
            self.is_running = False

    def get_status(self) -> dict:
        return {**self.status, 'is_running': self.is_running}

    def get_history(self) -> list[dict]:
        return self.history

    def get_weight_snapshots(self) -> list[dict]:
        return self.weight_snapshots


# Singleton instance
_pipeline: TrainingPipeline | None = None


def get_pipeline() -> TrainingPipeline:
    global _pipeline
    if _pipeline is None:
        _pipeline = TrainingPipeline()
    return _pipeline
