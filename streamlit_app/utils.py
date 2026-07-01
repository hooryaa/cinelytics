from __future__ import annotations

from typing import Any
import importlib

import streamlit as st

def import_optional(module_name: str) -> Any | None:
    try:
        return importlib.import_module(module_name)
    except ImportError:
        return None


def format_currency(value: float | int | None) -> str:
    if value is None:
        return '--'
    return f"${value:,.0f}"


def format_percent(value: float | None, decimals: int = 1) -> str:
    if value is None:
        return '--'
    return f"{value * 100:.{decimals}f}%"


def safe_divide(numerator: float | int | None, denominator: float | int | None) -> float | None:
    if numerator is None or denominator in (None, 0):
        return None
    return float(numerator) / float(denominator)


def render_empty_state(message: str) -> None:
    st.info(message)
