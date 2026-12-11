"""Encode passages and questions using the same pinned Model2Vec weights."""
from pathlib import Path

import numpy as np
from model2vec import StaticModel

ROOT = Path(__file__).resolve().parent
ENCODER = ROOT / "assets" / "encoder"
INDEX = ROOT / "index.sqlite3"
MODEL_REV = "bf8b056651a2c21b8d2565580b8569da283cab23"


def embed(model, texts):
    matrix = np.asarray(model.encode(texts, show_progress_bar=False), dtype="<f4")
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    return np.ascontiguousarray(matrix / np.maximum(norms, 1e-12), dtype="<f4")


def load_encoder():
    return StaticModel.from_pretrained(str(ENCODER))
