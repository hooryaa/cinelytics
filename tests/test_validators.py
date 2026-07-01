import unittest

from quality.validators import ValidationResult, validate_movie_payload


class ValidatorTests(unittest.TestCase):
    def test_valid_payload_is_accepted(self) -> None:
        result = validate_movie_payload(
            {
                'id': 12,
                'title': 'Inception',
                'release_date': '2010-07-16',
                'budget': 160000000,
                'revenue': 836836967,
                'genres': [{'name': 'Sci-Fi'}],
                'production_companies': [{'name': 'Warner Bros.'}],
            }
        )

        self.assertTrue(result.is_valid)
        self.assertEqual(result.normalized_payload['tmdb_id'], 12)
        self.assertEqual(result.normalized_payload['title'], 'Inception')

    def test_invalid_budget_is_rejected(self) -> None:
        result = validate_movie_payload({'id': 12, 'title': 'Bad', 'budget': -100})

        self.assertFalse(result.is_valid)
        self.assertIn('budget', result.errors[0])


if __name__ == '__main__':
    unittest.main()
