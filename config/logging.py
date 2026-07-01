from __future__ import annotations

import logging

from config.settings import settings


def configure_logging(level: str | None = None) -> logging.Logger:
    log_level = (level or settings.log_level).upper()
    logging.basicConfig(
        level=getattr(logging, log_level, logging.INFO),
        format='%(asctime)s %(levelname)s %(name)s %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S',
    )
    return logging.getLogger('cinelytics')
