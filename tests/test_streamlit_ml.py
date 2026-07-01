from __future__ import annotations

import unittest

from streamlit_app.ml import MovieSuccessModel, build_predict_payload


class StreamlitMLTests(unittest.TestCase):
    def test_model_predicts_with_valid_input(self) -> None:
        model = MovieSuccessModel()
        payload = build_predict_payload(
            budget=30_000_000,
            genre='Action',
            runtime=120,
            release_month=7,
            original_language='en',
            popularity=45.0,
            vote_average=7.0,
            director_popularity=55.0,
        )
        result = model.predict(payload)
        self.assertIn('predicted_revenue', result)
        self.assertIn('predicted_roi', result)
        self.assertIn('success_probability', result)
        self.assertGreaterEqual(result['predicted_revenue'], 0)
        self.assertGreaterEqual(result['success_probability'], 0.0)
        self.assertLessEqual(result['success_probability'], 1.0)


if __name__ == '__main__':
    unittest.main()
