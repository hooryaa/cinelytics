import unittest

from config.settings import Settings, get_settings


class ConfigTests(unittest.TestCase):
    def test_settings_builds_database_url_when_missing(self) -> None:
        settings = Settings(
            postgres_user='postgres',
            postgres_password='secret',
            postgres_host='localhost',
            postgres_port=5432,
            postgres_db='cinelytics',
            tmdb_api_key='tmdb-key',
            database_url=None,
        )

        self.assertEqual(
            settings.database_url,
            'postgresql://postgres:secret@localhost:5432/cinelytics',
        )

    def test_tmdb_api_key_is_required(self) -> None:
        with self.assertRaises(ValueError):
            get_settings(require_api_keys=True)

    def test_default_postgres_host_is_localhost(self) -> None:
        settings = Settings(
            tmdb_api_key='tmdb-key',
        )

        self.assertEqual(settings.postgres_host, 'localhost')

    def test_allow_localhost_fallback_defaults_false(self) -> None:
        settings = Settings(
            tmdb_api_key='tmdb-key',
        )

        self.assertFalse(settings.allow_localhost_fallback)


if __name__ == '__main__':
    unittest.main()
