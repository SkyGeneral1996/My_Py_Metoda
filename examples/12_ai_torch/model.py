"""Архитектура небольшой свёрточной нейросети для цифр 8×8."""

from __future__ import annotations

import random

import numpy as np
import torch
from torch import nn

RANDOM_STATE = 42


class DigitsNet(nn.Module):
    """CNN: свёртки извлекают признаки, dropout уменьшает переобучение."""

    def __init__(self) -> None:
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(in_channels=1, out_channels=16, kernel_size=3, padding=1),
            nn.BatchNorm2d(16),
            nn.ReLU(),
            nn.MaxPool2d(kernel_size=2),
            nn.Conv2d(in_channels=16, out_channels=32, kernel_size=3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(),
            nn.MaxPool2d(kernel_size=2),
        )
        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Linear(32 * 2 * 2, 128),
            nn.ReLU(),
            nn.Dropout(p=0.25),
            nn.Linear(128, 10),
        )

    def forward(self, images: torch.Tensor) -> torch.Tensor:
        """Возвращает десять необработанных оценок (logits), без softmax."""
        return self.classifier(self.features(images))


def set_seed(seed: int = RANDOM_STATE) -> None:
    """Задаёт seed основным источникам случайности для повторяемого эксперимента."""
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False
    torch.use_deterministic_algorithms(True)


def get_device() -> torch.device:
    """Использует CUDA при наличии, иначе CPU; MPS поддерживается на macOS."""
    if torch.cuda.is_available():
        return torch.device("cuda")
    if torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


if __name__ == "__main__":
    set_seed(RANDOM_STATE)
    network = DigitsNet()
    demo_images = torch.zeros((2, 1, 8, 8))
    logits = network(demo_images)
    print("Форма logits:", tuple(logits.shape))
    print("Параметров:", sum(parameter.numel() for parameter in network.parameters()))
