from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
import shap

MODEL_FILE = Path(__file__).resolve().parent / 'models' / 'movie_success_model.joblib'


class MovieSuccessModel:
    def __init__(self) -> None:
        if not MODEL_FILE.exists():
            raise FileNotFoundError(f'Model artifact not found: {MODEL_FILE}')
        artifact = joblib.load(MODEL_FILE)
        self.pipeline = artifact['pipeline']
        self.background = artifact['background']
        self.explainer = shap.Explainer(self.pipeline.predict, self.background)

    def predict(self, payload: dict[str, Any]) -> dict[str, Any]:
        input_df = pd.DataFrame([payload])
        revenue_pred = float(self.pipeline.predict(input_df)[0])
        revenue_pred = max(revenue_pred, 0.0)
        budget = float(payload.get('budget') or 1)
        roi = revenue_pred / max(budget, 1)
        success_probability = self._calculate_success_probability(revenue_pred, roi, payload)
        revenue_category = self._categorize_revenue(revenue_pred)
        confidence = self._estimate_confidence(revenue_pred, input_df)
        try:
            shap_values = self.explainer(input_df)
            shap_dict = {name: float(val) for name, val in zip(shap_values.feature_names, shap_values.values[0])}
        except Exception:
            shap_dict = {
                'budget': float(payload.get('budget') or 0),
                'popularity': float(payload.get('popularity') or 0),
                'vote_average': float(payload.get('vote_average') or 0),
                'runtime': float(payload.get('runtime') or 0),
            }
        explanation = self._build_explanation(shap_dict)
        return {
            'predicted_revenue': revenue_pred,
            'predicted_roi': roi,
            'success_probability': success_probability,
            'revenue_category': revenue_category,
            'confidence': confidence,
            'shap_values': shap_dict,
            'explanation': explanation,
        }

    @staticmethod
    def _calculate_success_probability(revenue_pred: float, roi: float, payload: dict[str, Any]) -> float:
        score = 0.5
        score += min(max((roi - 0.5) * 0.25, -0.25), 0.25)
        score += min(max((payload.get('popularity', 0) - 30) / 200, -0.2), 0.2)
        score += min(max((payload.get('vote_average', 5) - 6) / 20, -0.15), 0.15)
        return float(min(max(score, 0.01), 0.99))

    @staticmethod
    def _categorize_revenue(revenue_pred: float) -> str:
        if revenue_pred >= 150_000_000:
            return 'Blockbuster'
        if revenue_pred >= 70_000_000:
            return 'Hit'
        if revenue_pred >= 25_000_000:
            return 'Moderate'
        return 'Niche'

    @staticmethod
    def _estimate_confidence(revenue_pred: float, input_df: pd.DataFrame) -> float:
        return float(min(max(0.6, 1 - abs(revenue_pred) / 300_000_000), 0.95))

    @staticmethod
    def _build_explanation(shap_values: dict[str, float]) -> str:
        sorted_features = sorted(shap_values.items(), key=lambda item: item[1], reverse=True)
        positive = [name for name, value in sorted_features if value > 0][:3]
        negative = [name for name, value in sorted_features if value < 0][:3]
        positive_text = ', '.join(positive) if positive else 'balanced features'
        negative_text = ', '.join(negative) if negative else 'no limiting factors'
        return (
            f"The model expects stronger performance because of {positive_text}, "
            f"with some caution from {negative_text}."
        )


def build_predict_payload(
    budget: float,
    genre: str,
    runtime: int,
    release_month: int,
    original_language: str,
    popularity: float,
    vote_average: float,
    director_popularity: float,
) -> dict[str, Any]:
    return {
        'budget': budget,
        'genre': genre,
        'runtime': runtime,
        'release_month': release_month,
        'original_language': original_language,
        'popularity': popularity,
        'vote_average': vote_average,
        'director_popularity': director_popularity,
    }
