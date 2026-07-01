from __future__ import annotations

import streamlit as st


def inject_style() -> None:
    st.markdown(
        """
        <style>
        :root{
            --bg:#0f1115;
            --panel:#0b0d0f;
            --muted:#a8b0bd;
            --accent:#ffb74d;
            --primary:#1f7bd7;
            --success:#2ecc71;
            --danger:#e74c3c;
            --card:#0f1720;
        }
        .stApp {
            background: linear-gradient(180deg, #0b0f14 0%, #071018 100%);
            color: #e6eef6;
            transition: background 0.5s ease, color 0.3s ease;
        }
        .stSidebar {
            background: #07121a;
            color: #e6eef6;
        }
        .css-18e3th9 {
            padding-top: 0rem;
        }
        .stButton>button {
            background-color: var(--primary);
            color: white;
            border-radius: 0.6rem;
            border: none;
            transition: transform .12s ease, box-shadow .12s ease;
        }
        .stButton>button:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 18px rgba(31,123,215,0.16);
        }
        .big-number {
            font-size: 2.25rem;
            font-weight: 700;
        }
        .metric-label {
            color: #6c7a95;
        }
        /* Executive Insights specific */
        .exec-brief { padding: 1rem; border-radius: 0.75rem; background: linear-gradient(180deg, rgba(255,255,255,0.02), rgba(0,0,0,0.08)); }
        .insight-card { background: linear-gradient(180deg, rgba(255,255,255,0.01), rgba(0,0,0,0.06)); padding: 1rem; border-radius: 0.5rem; margin-bottom: 0.75rem; }
        .insight-title { font-weight:700; font-size:1.05rem }
        .badge { padding: 0.2rem 0.5rem; border-radius: 0.4rem; font-weight:600; font-size:0.8rem }
        .badge.INFO{ background: rgba(255,255,255,0.04); color:var(--muted)}
        .badge.SUCCESS{ background: rgba(46,204,113,0.12); color:var(--success)}
        .badge.OPPORTUNITY{ background: rgba(255,183,77,0.12); color:var(--accent)}
        .badge.WARNING{ background: rgba(231,76,60,0.12); color:var(--danger)}
        .kpi { font-size:1.6rem; font-weight:800; transition: all 0.6s cubic-bezier(.2,.8,.2,1); }
        .kpi.animated { transform: translateY(-4px); }
        </style>
        """,
        unsafe_allow_html=True,
    )
