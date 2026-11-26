"""Обучает CNN на sklearn.datasets.load_digits без torchvision.

Запуск из корня проекта:
    python examples/12_ai_torch/train_digits.py
"""

from __future__ import annotations

import argparse
import platform
import random
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import torch
from sklearn.datasets import load_digits
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from torch import nn
from torch.utils.data import DataLoader, Dataset

from model import DigitsNet, get_device, set_seed

ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = ROOT / "models" / "digits_model.pt"
RANDOM_STATE = 42
BATCH_SIZE = 64
MODEL_VERSION = "1.0.0"


class DigitsDataset(Dataset):
    """Преобразует массивы NumPy в тензоры, которые понимает DataLoader."""

    def __init__(self, features: np.ndarray, labels: np.ndarray) -> None:
        self.features = torch.as_tensor(features, dtype=torch.float32)
        self.labels = torch.as_tensor(labels, dtype=torch.long)

    def __len__(self) -> int:
        return len(self.labels)

    def __getitem__(self, index: int) -> tuple[torch.Tensor, torch.Tensor]:
        return self.features[index], self.labels[index]


def prepare_data() -> tuple[DataLoader, DataLoader, DataLoader]:
    """Возвращает train/validation/test загрузчики со стратифицированным split."""
    features, labels = load_digits(return_X_y=True)
    images = features.reshape(-1, 1, 8, 8).astype(np.float32) / 16.0

    X_train_val, X_test, y_train_val, y_test = train_test_split(
        images,
        labels,
        test_size=0.20,
        stratify=labels,
        random_state=RANDOM_STATE,
    )
    X_train, X_val, y_train, y_val = train_test_split(
        X_train_val,
        y_train_val,
        test_size=0.20,
        stratify=y_train_val,
        random_state=RANDOM_STATE,
    )

    generator = torch.Generator().manual_seed(RANDOM_STATE)
    train_loader = DataLoader(
        DigitsDataset(X_train, y_train),
        batch_size=BATCH_SIZE,
        shuffle=True,
        generator=generator,
        num_workers=0,
    )
    val_loader = DataLoader(DigitsDataset(X_val, y_val), batch_size=BATCH_SIZE, shuffle=False)
    test_loader = DataLoader(DigitsDataset(X_test, y_test), batch_size=BATCH_SIZE, shuffle=False)
    return train_loader, val_loader, test_loader


def train_epoch(
    model: DigitsNet,
    loader: DataLoader,
    loss_function: nn.Module,
    optimizer: torch.optim.Optimizer,
    device: torch.device,
) -> float:
    model.train()
    total_loss = 0.0
    for images, labels in loader:
        images = images.to(device)
        labels = labels.to(device)

        optimizer.zero_grad(set_to_none=True)
        logits = model(images)
        loss = loss_function(logits, labels)
        loss.backward()
        optimizer.step()
        total_loss += float(loss.item()) * len(labels)
    return total_loss / len(loader.dataset)


def evaluate(
    model: DigitsNet,
    loader: DataLoader,
    loss_function: nn.Module,
    device: torch.device,
) -> tuple[float, float]:
    model.eval()
    total_loss = 0.0
    predictions: list[int] = []
    targets: list[int] = []
    with torch.no_grad():
        for images, labels in loader:
            images = images.to(device)
            labels = labels.to(device)
            logits = model(images)
            total_loss += float(loss_function(logits, labels).item()) * len(labels)
            predictions.extend(logits.argmax(dim=1).cpu().tolist())
            targets.extend(labels.cpu().tolist())
    accuracy = float(accuracy_score(targets, predictions))
    return total_loss / len(loader.dataset), accuracy


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--epochs", type=int, default=60, help="максимум эпох")
    parser.add_argument("--patience", type=int, default=8, help="эпох без улучшения до остановки")
    args = parser.parse_args()

    random.seed(RANDOM_STATE)
    np.random.seed(RANDOM_STATE)
    torch.manual_seed(RANDOM_STATE)
    set_seed(RANDOM_STATE)
    device = get_device()
    print("Устройство:", device)

    train_loader, val_loader, test_loader = prepare_data()
    print(
        "Train/val/test:",
        len(train_loader.dataset),
        len(val_loader.dataset),
        len(test_loader.dataset),
    )

    model = DigitsNet().to(device)
    loss_function = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3, weight_decay=1e-4)

    best_accuracy = -1.0
    best_epoch = 0
    epochs_without_improvement = 0
    best_state: dict[str, torch.Tensor] = {}

    for epoch in range(1, args.epochs + 1):
        train_loss = train_epoch(model, train_loader, loss_function, optimizer, device)
        val_loss, val_accuracy = evaluate(model, val_loader, loss_function, device)
        print(
            f"Epoch {epoch:02d}: train_loss={train_loss:.4f}, "
            f"val_loss={val_loss:.4f}, val_accuracy={val_accuracy:.4f}"
        )

        if val_accuracy > best_accuracy + 1e-4:
            best_accuracy = val_accuracy
            best_epoch = epoch
            best_state = deepcopy(model.state_dict())
            epochs_without_improvement = 0
        else:
            epochs_without_improvement += 1
            if epochs_without_improvement >= args.patience:
                print(f"Early stopping на эпохе {epoch}; лучшая эпоха: {best_epoch}")
                break

    if not best_state:
        raise RuntimeError("Модель не обучилась: нет сохранённого состояния")
    model.load_state_dict(best_state)
    _, test_accuracy = evaluate(model, test_loader, loss_function, device)
    print(f"Лучшая validation accuracy: {best_accuracy:.4f}")
    print(f"Test accuracy: {test_accuracy:.4f}")

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    checkpoint = {
        "model_version": MODEL_VERSION,
        "architecture": "DigitsNet",
        "state_dict": model.state_dict(),
        "input_shape": [1, 8, 8],
        "num_classes": 10,
        "class_names": [str(index) for index in range(10)],
        "pixel_scale": 16.0,
        "random_state": RANDOM_STATE,
        "best_epoch": best_epoch,
        "best_validation_accuracy": best_accuracy,
        "test_accuracy": test_accuracy,
        "environment": {
            "python": platform.python_version(),
            "torch": torch.__version__,
            "numpy": np.__version__,
            "device": str(device),
        },
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    torch.save(checkpoint, MODEL_PATH)
    print("Сохранено:", MODEL_PATH)


if __name__ == "__main__":
    main()
