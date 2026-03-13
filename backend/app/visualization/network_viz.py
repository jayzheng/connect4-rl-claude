"""Neural network architecture and weight visualization."""

import io
import base64
import numpy as np
import torch
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from app.ai.network import ResidualCNN


def get_architecture_info(model: ResidualCNN) -> dict:
    """Return the network architecture as a structured dict."""
    layers = []
    for name, module in model.named_modules():
        if name == '':
            continue
        params = sum(p.numel() for p in module.parameters(recurse=False))
        layer_info = {
            'name': name,
            'type': module.__class__.__name__,
            'params': params,
        }
        if hasattr(module, 'weight') and module.weight is not None:
            layer_info['shape'] = list(module.weight.shape)
        layers.append(layer_info)

    total_params = sum(p.numel() for p in model.parameters())
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)

    return {
        'layers': layers,
        'total_params': total_params,
        'trainable_params': trainable_params,
        'summary': _get_summary(model),
    }


def _get_summary(model: ResidualCNN) -> list[dict]:
    """Generate a high-level summary of the network blocks."""
    return [
        {'block': 'Input', 'shape': '(batch, 2, 6, 7)', 'description': 'Binary board encoding (2 channels: one per player)'},
        {'block': 'Conv2d + ReLU', 'shape': '(batch, 32, 6, 7)', 'description': 'Layer 1-2: Spatial feature extraction'},
        {'block': 'Conv2d + ReLU', 'shape': '(batch, 64, 6, 7)', 'description': 'Layer 3-4: Deeper pattern detection'},
        {'block': 'Flatten', 'shape': '(batch, 2688)', 'description': 'Layer 5: Reshape to 1-D vector'},
        {'block': 'Linear + ReLU', 'shape': '(batch, 128)', 'description': 'Layer 6: Feature compression'},
        {'block': 'ValueHead', 'shape': '(batch, 1)', 'description': 'Position value [-1, 1]'},
        {'block': 'PolicyHead', 'shape': '(batch, 42)', 'description': 'Move logits'},
    ]


def get_weight_heatmaps(model: ResidualCNN) -> list[dict]:
    """Generate heatmap images for conv layer weights.

    Returns list of {name, image_base64, shape, stats} dicts.
    """
    heatmaps = []

    for name, param in model.named_parameters():
        if 'conv' in name and 'weight' in name and param.dim() == 4:
            # Param shape: (out_channels, in_channels, H, W)
            weight = param.detach().cpu().numpy()

            # Create a heatmap of the average filter
            avg_filter = np.mean(np.abs(weight), axis=(0, 1))

            fig, ax = plt.subplots(1, 1, figsize=(4, 3))
            im = ax.imshow(avg_filter, cmap='viridis', aspect='auto')
            ax.set_title(f'{name}\n{list(param.shape)}', fontsize=8)
            plt.colorbar(im, ax=ax)
            plt.tight_layout()

            buf = io.BytesIO()
            fig.savefig(buf, format='png', dpi=80, bbox_inches='tight')
            plt.close(fig)
            buf.seek(0)
            img_base64 = base64.b64encode(buf.read()).decode()

            heatmaps.append({
                'name': name,
                'image': img_base64,
                'shape': list(param.shape),
                'stats': {
                    'mean': float(np.mean(weight)),
                    'std': float(np.std(weight)),
                    'min': float(np.min(weight)),
                    'max': float(np.max(weight)),
                },
            })

    return heatmaps


def get_weight_distribution(model: ResidualCNN) -> dict:
    """Get weight distribution data for all layers."""
    distributions = []
    for name, param in model.named_parameters():
        if param.requires_grad:
            data = param.detach().cpu().numpy().flatten()
            distributions.append({
                'name': name,
                'mean': float(np.mean(data)),
                'std': float(np.std(data)),
                'min': float(np.min(data)),
                'max': float(np.max(data)),
                'histogram': {
                    'counts': np.histogram(data, bins=50)[0].tolist(),
                    'bin_edges': np.histogram(data, bins=50)[1].tolist(),
                },
            })
    return {'distributions': distributions}
