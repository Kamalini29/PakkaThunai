from __future__ import annotations

import os

import streamlit as st
from dotenv import load_dotenv

from sarvam_client import SarvamAPIError, SarvamClient


load_dotenv()

LANGUAGES = {
    "English": ("en-IN", "English"),
    "தமிழ் (Tamil)": ("ta-IN", "Tamil"),
    "Tanglish": ("ta-IN", "Tanglish (Tamil-English code-mixing, Latin script)"),
    "हिन्दी (Hindi)": ("hi-IN", "Hindi"),
    "മലയാളം (Malayalam)": ("ml-IN", "Malayalam"),
    "తెలుగు (Telugu)": ("te-IN", "Telugu"),
}

st.set_page_config(
    page_title="Pakkathunai — your reading companion",
    page_icon="📖",
    layout="centered",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');
    .stApp { background: #fbf7ef; color: #2c2925; }
    h1, h2, h3 { font-family: 'Playfair Display', Georgia, serif; color: #283b32; }
    p, label, button { font-family: 'DM Sans', sans-serif; }
    .intro { color: #6f6a60; font-size: 1.05rem; margin-top: -0.5rem; }
    .note-card {
      background: #f1eadc; border-left: 4px solid #bd7c4b; border-radius: 8px;
      padding: 1rem 1.15rem; margin: 0.5rem 0 1rem;
    }
    .recap-card {
      background: #edf2eb; border: 1px solid #dce6d8; border-radius: 14px;
      padding: 1.2rem 1.4rem; margin: 0.7rem 0 1rem;
    }
    div.stButton > button[kind="primary"] {
      background: #315746; border-color: #315746; border-radius: 10px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("📖 Pakkathunai")
st.markdown(
    '<p class="intro">பக்கத்துணை — a reading companion that stays beside you.</p>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="note-card">Read a little. Hear the heart of it. Remember it tomorrow.</div>',
    unsafe_allow_html=True,
)

selected_language = st.selectbox("Recap language", list(LANGUAGES))
language_code, language_name = LANGUAGES[selected_language]
uploaded_file = st.file_uploader(
    "Add a page or document",
    type=["pdf", "png", "jpg", "jpeg", "webp"],
    help="Upload a PDF or a clear page image. If extraction does not work, paste the passage below.",
)
voice_passage = st.audio_input(
    "Or record a short passage",
    help="Record up to 30 seconds. You can also paste a voice-note transcription below.",
)
passage_input = st.text_area(
    "Or paste / type the passage you're reading",
    height=180,
    placeholder="A paragraph, a page, or even a voice-note transcription…",
)

make_recap = st.button(
    "Make my Audio Bite",
    type="primary",
    use_container_width=True,
    disabled=not (uploaded_file or voice_passage or passage_input.strip()),
)

if make_recap:
    api_key = os.getenv("SARVAM_API_KEY", "").strip()
    if not api_key:
        st.error(
            "Add SARVAM_API_KEY to your .env file (or Streamlit secrets) to get started."
        )
    else:
        client = SarvamClient(api_key)
        passage = passage_input.strip()
        if uploaded_file is not None:
            try:
                with st.spinner("Reading your page…"):
                    passage = client.extract_document_text(
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        language_code,
                    )
                st.success("Page text extracted.")
            except SarvamAPIError as exc:
                if passage:
                    st.warning(
                        f"Could not read the uploaded file ({exc}). "
                        "I’ll use the passage you pasted instead."
                    )
                elif voice_passage is not None:
                    st.warning(
                        f"Could not read the uploaded file ({exc}); "
                        "I’ll try the voice recording instead."
                    )
                    try:
                        with st.spinner("Transcribing your passage…"):
                            passage = client.transcribe_audio(
                                "reading.wav",
                                voice_passage.getvalue(),
                                language_code,
                            )
                        st.write(f"**I heard:** {passage}")
                    except SarvamAPIError as voice_error:
                        st.error(
                            f"Voice transcription was unavailable: {voice_error} "
                            "Paste or type the passage below and try again."
                        )
                else:
                    st.error(
                        f"Could not read the uploaded file: {exc} "
                        "Paste or type the passage below and try again."
                    )
                    passage = ""
        elif voice_passage is not None:
            try:
                with st.spinner("Transcribing your passage…"):
                    passage = client.transcribe_audio(
                        "reading.wav", voice_passage.getvalue(), language_code
                    )
                st.write(f"**I heard:** {passage}")
            except SarvamAPIError as exc:
                if passage:
                    st.warning(
                        f"Voice transcription was unavailable ({exc}); "
                        "I’ll use the passage you typed instead."
                    )
                else:
                    st.error(
                        f"Voice transcription was unavailable: {exc} "
                        "Paste or type the passage below and try again."
                    )

        if passage:
            try:
                with st.spinner("Finding the ideas worth keeping…"):
                    study = client.create_recap(passage, language_name)
                st.session_state["study"] = study
                st.session_state["passage"] = passage
                st.session_state["study_language"] = language_name
                st.session_state["study_language_code"] = language_code
                st.session_state["study_audio"] = None
                try:
                    with st.spinner("Preparing your spoken recap…"):
                        st.session_state["study_audio"] = client.text_to_speech(
                            study["audio_recap"], language_code
                        )
                except SarvamAPIError as exc:
                    st.info(
                        "Your written recap is ready; audio could not be prepared "
                        f"right now. ({exc})"
                    )
            except SarvamAPIError as exc:
                st.error(f"Could not make your recap: {exc}")

study = st.session_state.get("study")
if study:
    st.divider()
    st.subheader("Your Audio Bite")
    st.info(study["audio_recap"])
    client_key = os.getenv("SARVAM_API_KEY", "").strip()
    audio = st.session_state.get("study_audio")
    if audio:
        st.audio(audio, format="audio/wav")
    elif st.button("Try spoken recap again"):
        try:
            audio = SarvamClient(client_key).text_to_speech(
                study["audio_recap"], st.session_state["study_language_code"]
            )
            st.session_state["study_audio"] = audio
            st.rerun()
        except (SarvamAPIError, ValueError) as exc:
            st.error(f"Audio is still unavailable: {exc}")

    st.subheader("A hook to hold onto")
    st.success(study["memory_hook"])
    st.subheader("A gentle check-in")
    st.caption("Try answering from memory before you peek.")
    for number, question in enumerate(study["recall_questions"], start=1):
        with st.expander(f"{number}. {question['q']}"):
            st.write(question["answer"])

    st.subheader("Say it back (or type it)")
    voice_answer = st.audio_input(
        "Record a short answer",
        help="If the microphone is unavailable, you can type your recall below.",
    )
    typed_answer = st.text_area(
        "Your recall",
        key="typed_recall",
        placeholder="What do you remember from the passage?",
        height=100,
    )
    if st.button(
        "Check my recall",
        disabled=not (voice_answer or typed_answer.strip()),
    ):
        answer = typed_answer.strip()
        if voice_answer is not None:
            try:
                with st.spinner("Listening to your answer…"):
                    transcript = SarvamClient(client_key).transcribe_audio(
                        "recall.wav",
                        voice_answer.getvalue(),
                        st.session_state["study_language_code"],
                    )
                st.write(f"**I heard:** {transcript}")
                if not answer:
                    answer = transcript
            except SarvamAPIError as exc:
                if answer:
                    st.warning(
                        f"Voice transcription was unavailable ({exc}); "
                        "I’ll check the answer you typed."
                    )
                else:
                    st.error(
                        f"Voice transcription was unavailable: {exc} "
                        "Type your answer above and try again."
                    )

        if answer:
            try:
                with st.spinner("Reflecting on what you remembered…"):
                    feedback = SarvamClient(client_key).evaluate_recall(
                        st.session_state["passage"],
                        answer,
                        st.session_state["study_language"],
                    )
                st.markdown(f"**{feedback['feedback']}**")
                col_remembered, col_missed = st.columns(2)
                with col_remembered:
                    st.markdown("**You remembered**")
                    for item in feedback["remembered"]:
                        st.write(f"• {item}")
                with col_missed:
                    st.markdown("**Worth revisiting**")
                    for item in feedback["missed"]:
                        st.write(f"• {item}")
            except SarvamAPIError as exc:
                st.error(f"Could not check your recall: {exc}")

st.caption("Your passage stays in this session; nothing is saved as a reading history.")
