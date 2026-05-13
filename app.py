import json
import random
import streamlit as st
import tempfile
import pyttsx3
import whisper
import os
import sys

from feedback import get_feedback

page_style = """
<style>
body {
    background: linear-gradient(135deg, #0b1120, #08204a, #0f172a);
    color: #ecfeff;
}
.stApp {
    background-image: radial-gradient(circle at top left, rgba(59, 130, 246, 0.20), transparent 25%),
                      radial-gradient(circle at bottom right, rgba(34, 197, 94, 0.20), transparent 20%);
}
section.main {
    background: rgba(15, 23, 42, 0.95);
    border-radius: 28px;
    padding: 32px;
    box-shadow: 0 25px 120px rgba(15, 23, 42, 0.45);
}
.title-box {
    text-align: center;
    margin-bottom: 32px;
}
.title-box h1 {
    font-size: 4rem;
    color: #38bdf8;
    letter-spacing: 0.26em;
    text-transform: uppercase;
    margin: 0;
    text-shadow: 0 0 20px rgba(56, 189, 248, 0.45);
}
.stRadio div[role="radiogroup"] {
    justify-content: center;
}
.stButton>button {
    border-radius: 14px;
}
.stSidebar .css-1d391kg {
    background: rgba(15, 23, 42, 0.88);
    border-radius: 20px;
}
</style>
"""

file_map = {
    "Part 1": "part1.json",
    "Part 2": "part2.json",
    "Part 3": "part3.json",
}


def load_questions(path: str):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def get_new_question(selected_part: str):
    if selected_part == "Part 1":
        questions = load_questions(file_map["Part 1"])
        return random.choice(questions), None

    cue_cards = load_questions(file_map["Part 2"])
    card = random.choice(cue_cards)

    if selected_part == "Part 2":
        return card["topic"], card

    return card["related_question"], card


def text_to_speech(text):
    try:
        engine = pyttsx3.init()
        engine.setProperty("rate", 150)
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as f:
            temp_path = f.name
        engine.save_to_file(text, temp_path)
        engine.runAndWait()
        with open(temp_path, "rb") as f:
            return f.read()
    except Exception as e:
        st.error(f"Error in text-to-speech: {e}")
        return None


st.set_page_config(page_title="IELTS Speaking Practice Bot", layout="wide")
st.markdown(page_style, unsafe_allow_html=True)

st.markdown(
    "<div class='title-box'><h1>IELTS SPEAKING PRACTICE BOT</h1></div>",
    unsafe_allow_html=True,
)

secrets_api_key = st.secrets.get("openai_api_key", "")
openai_api_key = st.sidebar.text_input(
    "OpenAI API Key",
    type="password",
    value=secrets_api_key,
    placeholder="sk-...",
    help="Paste your OpenAI API key here to enable real feedback.",
)
openai_api_key = openai_api_key.strip()

selected_part = st.sidebar.selectbox("Choose Speaking Part", ["Part 1", "Part 2", "Part 3"])

st.sidebar.markdown("---")
st.sidebar.info(
    "If no OpenAI API key is provided, the app will show demo feedback. You can also store it in .streamlit/secrets.toml as openai_api_key."
)

if "current_part" not in st.session_state or st.session_state.current_part != selected_part:
    st.session_state.current_part = selected_part
    st.session_state.current_question, st.session_state.current_card = get_new_question(selected_part)

if st.button("🎲 Generate New Question"):
    st.session_state.current_question, st.session_state.current_card = get_new_question(selected_part)

if selected_part == "Part 2":
    st.warning(
        "⏱️ In the real IELTS test, you have 1 minute to prepare and 1–2 minutes to speak."
    )

st.subheader(f"📌 {selected_part} Question")

if selected_part == "Part 2":
    st.info(st.session_state.current_card["topic"])
    st.markdown("**Cue Card Prompts:**")
    for prompt in st.session_state.current_card["prompts"]:
        st.markdown(f"- {prompt}")
elif selected_part == "Part 3":
    st.info(st.session_state.current_question)
    st.markdown("**Related Part 2 Topic:**")
    st.write(st.session_state.current_card["topic"])
else:
    st.info(st.session_state.current_question)

st.subheader("✍️ Type Your Answer")
answer = st.text_area(
    "Your response:",
    height=250,
    placeholder="Write your answer here...",
)

if answer:
    word_count = len(answer.split())
    st.caption(f"Word Count: {word_count}")

if st.button("📝 Evaluate My Answer"):
    if not answer.strip():
        st.error("Please enter your answer before evaluation.")
    else:
        with st.spinner("Analyzing your response..."):
            feedback = get_feedback(
                st.session_state.current_question,
                answer,
                api_key=openai_api_key,
            )

        st.markdown("---")
        st.subheader("📊 Evaluation Result")
        st.markdown(feedback)

        if st.button("🔊 Listen to Feedback"):
            with st.spinner("Generating voice feedback..."):
                audio_feedback = text_to_speech(feedback)
                if audio_feedback:
                    st.audio(audio_feedback, format="audio/mp3")

st.markdown("---")
st.caption("Built with Python, Streamlit, and OpenAI")
