from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline

MODEL_DIR = Path(__file__).resolve().parent.parent / 'streamlit_app' / 'models'
MODEL_DIR.mkdir(parents=True, exist_ok=True)
MODEL_FILE = MODEL_DIR / 'movie_success_model.joblib'


def create_synthetic_movie_data(n: int = 2400) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    genres = ['Action', 'Comedy', 'Drama', 'Horror', 'Sci-Fi', 'Romance', 'Thriller', 'Adventure']
    languages = ['en', 'fr', 'es', 'de', 'it', 'ja', 'ko', 'pt']

    data = {
        'budget': rng.integers(3_000_000, 180_000_000, size=n).astype(float),
        'runtime': rng.integers(75, 180, size=n).astype(float),
        'release_month': rng.integers(1, 13, size=n).astype(float),
        'genre': rng.choice(genres, size=n),
        'original_language': rng.choice(languages, size=n),
        'popularity': rng.uniform(5, 90, size=n),
        'vote_average': rng.uniform(3.0, 8.5, size=n),
        'director_popularity': rng.uniform(10, 90, size=n),
    }
    df = pd.DataFrame(data)
    season_factor = df['release_month'].map({1: 0.9, 2: 0.85, 3: 0.95, 4: 1.0, 5: 1.05, 6: 1.1, 7: 1.2, 8: 1.15, 9: 1.05, 10: 1.0, 11: 0.95, 12: 1.1})
    genre_factor = df['genre'].map({
        'Action': 1.2,
        'Comedy': 1.0,
        'Drama': 0.85,
        'Horror': 0.75,
        'Sci-Fi': 1.1,
        'Romance': 0.9,
        'Thriller': 1.0,
        'Adventure': 1.15,
    })
    quality = 0.4 + 0.03 * df['popularity'] + 0.05 * df['vote_average'] + 0.02 * df['director_popularity']
    noise = rng.normal(0, 15_000_000, size=n)
    df['revenue'] = (df['budget'] * quality * genre_factor * season_factor).clip(lower=0) + noise
    df['revenue'] = df['revenue'].clip(lower=1_000_000)
    return df


def build_model() -> None:
    df = create_synthetic_movie_data()
    X = df.drop(columns=['revenue'])
    y = df['revenue']

    numeric_features = ['budget', 'runtime', 'popularity', 'vote_average', 'director_popularity']
    categorical_features = ['genre', 'original_language', 'release_month']

    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), numeric_features),
            ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), categorical_features),
        ],
        remainder='passthrough',
    )

    pipeline = Pipeline(
        steps=[
            ('preprocessor', preprocessor),
            ('regressor', HistGradientBoostingRegressor(max_iter=200, random_state=42)),
        ]
    )

    pipeline.fit(X, y)
    background = X.sample(n=128, random_state=42)
    artifact = {'pipeline': pipeline, 'background': background}
    joblib.dump(artifact, MODEL_FILE)
    print(f'Saved model artifact to {MODEL_FILE}')


if __name__ == '__main__':
    build_model()
