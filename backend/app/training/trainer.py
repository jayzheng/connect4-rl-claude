"""Neural network training from self-play data."""

import torch
import torch.nn.functional as F
import numpy as np

from app.ai.network import ResidualCNN, convert_to_model_input, masked_policy_loss
from app.ai.memory import Memory
from app.config import BATCH_SIZE, TRAINING_LOOPS, LEARNING_RATE, MOMENTUM, REG_CONST


def train_model(model: ResidualCNN, memory: Memory,
                training_loops: int = TRAINING_LOOPS,
                batch_size: int = BATCH_SIZE) -> list[dict]:
    """Train the model on data from long-term memory.

    Returns list of loss records per training loop iteration.
    """
    model.train()
    optimizer = torch.optim.SGD(
        model.parameters(),
        lr=LEARNING_RATE,
        momentum=MOMENTUM,
        weight_decay=REG_CONST,
    )

    loss_history = []

    for i in range(training_loops):
        samples = memory.sample(batch_size)

        states = np.array([convert_to_model_input(s['state']) for s in samples])
        target_values = np.array([s['value'] for s in samples], dtype=np.float32)
        target_policies = np.array([s['AV'] for s in samples], dtype=np.float32)

        states_t = torch.FloatTensor(states)
        values_t = torch.FloatTensor(target_values).unsqueeze(1)
        policies_t = torch.FloatTensor(target_policies)

        optimizer.zero_grad()
        pred_values, pred_logits = model(states_t)

        value_loss = F.mse_loss(pred_values, values_t)
        policy_loss = masked_policy_loss(pred_logits, policies_t)
        total_loss = 0.5 * value_loss + 0.5 * policy_loss

        total_loss.backward()
        optimizer.step()

        loss_history.append({
            'iteration': i,
            'value_loss': value_loss.item(),
            'policy_loss': policy_loss.item(),
            'total_loss': total_loss.item(),
        })

    return loss_history
