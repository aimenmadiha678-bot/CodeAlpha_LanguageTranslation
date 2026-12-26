import streamlit as st
from deep_translator import GoogleTranslator
from gtts import gTTS
import io

# 1. Page Setup & Styling
st.set_page_config(page_title="LinguaMagic AI ✨", page_icon="🚀", layout="wide")

# Initialize session state to store translation history
if "history" not in st.session_state:
    st.session_state.history = []
if "sample_text" not in st.session_state:
    st.session_state.sample_text = ""

# Header
st.title("🚀 LinguaMagic: AI Language Translator")
st.markdown("Break language barriers instantly with **100+ languages**, **voice pronunciation**, and **smart history**!")
st.divider()

# Fetch supported languages dynamically
supported_langs = GoogleTranslator().get_supported_languages(as_dict=True)
lang_names = [lang.title() for lang in supported_langs.keys()]

# Sidebar: Quick Demo Phrases & History
with st.sidebar:
    st.header("⚡ Quick Try Phrases")
    st.caption("Click any phrase to load it instantly:")
    if st.button("👋 Friendly Greeting"):
        st.session_state.sample_text = "Hello! Welcome to my AI internship project. How are you doing today?"
    if st.button("🍕 Foodie Mode"):
        st.session_state.sample_text = "Excuse me, where can I find the best biryani and chai in town?"
    if st.button("💻 Tech Enthusiast"):
        st.session_state.sample_text = "Artificial Intelligence is transforming the future of software development!"
    
    st.divider()
    st.header("📜 Recent Translations")
    if st.session_state.history:
        for item in reversed(st.session_state.history[-5:]):
            st.info(f"**{item['target']}:** {item['translated']}")
    else:
        st.caption("Your translated phrases will appear here!")

# Main Layout: Side-by-Side Input & Output
left_col, right_col = st.columns(2, gap="large")

with left_col:
    st.subheader("📝 Original Text")
    source_lang = st.selectbox("From Language:", ["Auto-Detect"] + lang_names, index=0)
    input_text = st.text_area(
        "Type or paste your message:",
        value=st.session_state.sample_text,
        height=180,
        placeholder="Type something awesome here..."
    )
    # Live Word & Character Counter
    words = len(input_text.split()) if input_text.strip() else 0
    chars = len(input_text)
    st.caption(f"📊 **Stats:** {words} words | {chars} characters")

with right_col:
    st.subheader("🎯 Translated Output")
    default_idx = lang_names.index("Urdu") if "Urdu" in lang_names else 0
    target_lang = st.selectbox("To Language:", lang_names, index=default_idx)

    if st.button("✨ Translate Now", type="primary", use_container_width=True):
        if not input_text.strip():
            st.warning("⚠️ Oops! Please type something or pick a Quick Try Phrase from the sidebar.")
        else:
            with st.spinner("Translating magic in progress..."):
                try:
                    src_code = "auto" if source_lang == "Auto-Detect" else supported_langs[source_lang.lower()]
                    tgt_code = supported_langs[target_lang.lower()]

                    # Perform Translation
                    translated_text = GoogleTranslator(source=src_code, target=tgt_code).translate(input_text)

                    # Save to session history
                    st.session_state.history.append({
                        "target": target_lang,
                        "translated": translated_text
                    })

                    # Fun celebration effect
                    st.balloons()

                    # Display Result + One-Click Copy Box
                    st.success(translated_text)
                    st.caption("📋 Click the copy icon on the top-right of the box below:")
                    st.code(translated_text, language=None)

                    # Text-to-Speech Audio Player
                    try:
                        tts = gTTS(text=translated_text, lang=tgt_code)
                        audio_fp = io.BytesIO()
                        tts.write_to_fp(audio_fp)
                        st.markdown("🔊 **Listen to Pronunciation:**")
                        st.audio(audio_fp, format="audio/mp3")
                    except Exception:
                        st.info("🔇 Audio playback isn't supported for this specific language yet.")

                except Exception as e:
                    st.error(f"❌ Something went wrong: {e}")
