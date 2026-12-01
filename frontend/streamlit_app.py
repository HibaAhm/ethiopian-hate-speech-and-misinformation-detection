"""Streamlit demo shell for the three classification tasks.

The page collects a text and a task, then reports that inference is
unavailable. It does not display a label, a probability, or an explanation.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import streamlit as st

from ehsmd.config import load_config
from ehsmd.inference.service import ModelUnavailable, predict

st.set_page_config(
    page_title="EHS-MD demo",
    page_icon=None,
    layout="centered",
)

config = load_config()

st.title("Ethiopian misinformation and toxic speech detection")
st.caption(config["project"]["title"])
st.info(
    "This demo is a phase-0 shell. It does not score text. "
    "A model will be connected only after annotation and dataset validation."
)

with st.form("predict"):
    text = st.text_area("Post text", height=160)
    task = st.selectbox("Task", config["tasks"])
    language = st.selectbox("Language tag", ["unspecified", *config["project"]["languages"]])
    submitted = st.form_submit_button("Check availability")

if submitted:
    if not text.strip():
        st.warning("Enter some text first.")
    else:
        language_value = None if language == "unspecified" else language
        try:
            predict(text, task, language_value)
        except ModelUnavailable as exc:
            st.error(str(exc))
