from __future__ import annotations

from typing import Any, Dict, Optional
import requests
from requests import Response, Session
from tenacity import retry, stop_after_attempt, wait_exponential


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def fetch_json(session: Session, url: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Send an HTTP GET request and return the parsed JSON payload."""
    response: Response = session.get(url, params=params, timeout=15)
    response.raise_for_status()
    return response.json()
