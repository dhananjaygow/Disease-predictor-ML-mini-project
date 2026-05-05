import json
from pathlib import Path

import joblib
import numpy as np


class PredictionEngine:
    def __init__(self, model_dir: Path):
        self.model_dir = Path(model_dir)
        self.model = None
        self.feature_columns = []
        self.class_names = []
        self.metrics = {}
        self._load()

    def _load(self):
        model_path = self.model_dir / 'best_multidisease_model.joblib'
        metadata_path = self.model_dir / 'model_metadata.json'

        if model_path.exists() and metadata_path.exists():
            self.model = joblib.load(model_path)
            metadata = json.loads(metadata_path.read_text(encoding='utf-8'))
            self.feature_columns = metadata['feature_columns']
            self.class_names = metadata['class_names']
            self.metrics = metadata.get('metrics', {})

    @property
    def is_ready(self):
        return self.model is not None and bool(self.feature_columns)

    def predict(self, payload: dict):
        if not self.is_ready:
            raise RuntimeError('Model is not trained. Run scripts/train_models.py first.')

        vector = np.array([[float(payload.get(col, 0.0)) for col in self.feature_columns]])
        probabilities = self.model.predict_proba(vector)[0]
        top_indices = np.argsort(probabilities)[::-1][:3]

        top_results = [
            {
                'disease': self.class_names[idx],
                'probability': round(float(probabilities[idx]), 4)
            }
            for idx in top_indices
        ]
        return top_results


def load_symptom_features(model_dir: Path):
    metadata_path = Path(model_dir) / 'model_metadata.json'
    if not metadata_path.exists():
        return []
    metadata = json.loads(metadata_path.read_text(encoding='utf-8'))
    return metadata.get('symptom_columns', [])
