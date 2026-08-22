import streamlit as st

st.set_page_config(
    page_title="Meeting Summarizer",
    page_icon="🎙️",
    layout="wide"
)

st.title("🎙️ AI Meeting Summarizer")

st.write(
    "Upload a meeting recording to generate a transcript, "
    "summary, key decisions, and action items."
)