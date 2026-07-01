import os
from ingestion.extractors.tmdb_extractor import TMDBExtractor


def test_tmdb_extractor_api_key_required():
    extractor = TMDBExtractor(api_key='test_key')
    assert extractor.api_key == 'test_key'
