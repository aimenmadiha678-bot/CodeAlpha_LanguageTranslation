import streamlit as st
from deep_translator import GoogleTranslator, MyMemoryTranslator
from gtts import gTTS
import io

# 1. Page Setup & Styling
st.set_page_config(page_title="LinguaMagic AI 🚀", page_icon="🚀", layout="wide")

# Initialize Session State
if "history" not in st.session_state:
    st.session_state.history = []
if "sample_text" not in st.session_state:
    st.session_state.sample_text = ""
if "launched" not in st.session_state:
    st.session_state.launched = True
    st.toast("🚀 LinguaMagic Engines Ignited! Ready for translation.", icon="✨")

# 2. Custom Animated Rocket Flying Through Space Banner
st.markdown("""
<style>
@keyframes flyRocket {
    0% { left: -10%; transform: translateY(15px) rotate(45deg) scale(0.9); }
    25% { transform: translateY(-10px) rotate(42deg) scale(1.05); }
    50% { transform: translateY(10px) rotate(48deg) scale(1.1); }
    75% { transform: translateY(-8px) rotate(44deg) scale(1.05); }
    100% { left: 110%; transform: translateY(12px) rotate(45deg) scale(0.9); }
}

@keyframes twinkle {
    0%, 100% { opacity: 0.2; transform: scale(0.8); }
    50% { opacity: 1; transform: scale(1.2); }
}

.space-banner {
    position: relative;
    width: 100%;
    height: 150px;
    background: radial-gradient(ellipse at bottom, #1b2735 0%, #090a0f 100%);
    border-radius: 16px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    border: 1px solid #2e3b55;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
    margin-bottom: 20px;
}

.banner-title {
    color: #ffffff;
    font-size: 2.1rem;
    font-weight: 800;
    z-index: 2;
    text-shadow: 0 0 15px rgba(100, 181, 246, 0.8);
    margin: 0;
    text-align: center;
}

.banner-subtitle {
    color: #b0c4de;
    font-size: 1rem;
    z-index: 2;
    margin-top: 5px;
    text-align: center;
}

.rocket {
    position: absolute;
    top: 32%;
    font-size: 2.8rem;
    animation: flyRocket 7s linear infinite;
    z-index: 3;
    filter: drop-shadow(-12px 12px 8px rgba(255, 140, 0, 0.7));
}

.star {
    position: absolute;
    color: white;
    font-size: 0.9rem;
    animation: twinkle 2.5s infinite ease-in-out;
}
</style>

<div class="space-banner">
    <div class="star" style="top: 15%; left: 10%; animation-delay: 0s;">✦</div>
    <div class="star" style="top: 70%; left: 20%; animation-delay: 0.5s;">★</div>
    <div class="star" style="top: 25%; left: 35%; animation-delay: 1.2s;">✦</div>
    <div class="star" style="top: 80%; left: 50%; animation-delay: 0.3s;">✧</div>
    <div class="star" style="top: 20%; left: 68%; animation-delay: 1.7s;">★</div>
    <div class="star" style="top: 65%; left: 82%; animation-delay: 0.9s;">✦</div>
    <div class="star" style="top: 30%; left: 92%; animation-delay: 1.4s;">✧</div>
    <div class="rocket">🚀</div>
    <div class="banner-title">LinguaMagic: Universal AI Translator</div>
    <div class="banner-subtitle">Launching your words across 100+ languages at light speed ✨</div>
</div>
""", unsafe_allow_html=True)

# Cache language list so we don't spam Google's server on every click
@st.cache_data
def load_languages():
    try:
        return GoogleTranslator().get_supported_languages(as_dict=True)
    except Exception:
        return {
            "english": "en", "urdu": "ur", "hindi": "hi", "arabic": "ar",
            "french": "fr", "spanish": "es", "german": "de", "chinese simplified": "zh-CN",
            "japanese": "ja", "korean": "ko", "turkish": "tr", "russian": "ru"
        }

supported_langs = load_languages()
lang_names = [lang.title() for lang in supported_langs.keys()]

# Sidebar: Quick Demo Phrases & History
with st.sidebar:
    st.header("🛸 Mission Control")
    st.caption("Click any sample transmission to load:")
    if st.button("👋 Friendly Greeting"):
        st.session_state.sample_text = "Hello! Welcome to my AI internship project. How are you doing today?"
    if st.button("🍕 Foodie Mode"):
        st.session_state.sample_text = "Excuse me, where can I find the best biryani and chai in town?"
    if st.button("🌌 Space Explorer"):
        st.session_state.sample_text = "Artificial Intelligence is taking human communication to new galaxies!"
    
    st.divider()
    st.header("📜 Flight Log (History)")
    if st.session_state.history:
        for item in reversed(st.session_state.history[-5:]):
            st.info(f"**{item['target']}:** {item['translated']}")
    else:
        st.caption("Your translated transmissions will appear here!")

# Main Layout: Side-by-Side Input & Output
left_col, right_col = st.columns(2, gap="large")

with left_col:
    st.subheader("📝 Original Transmission")
    source_lang = st.selectbox("From Language:", ["Auto-Detect"] + lang_names, index=0)
    input_text = st.text_area(
        "Type or paste your message:",
        value=st.session_state.sample_text,
        height=180,
        placeholder="Type something awesome here..."
    )
    words = len(input_text.split()) if input_text.strip() else 0
    chars = len(input_text)
    st.caption(f"📊 **Telemetry:** {words} words | {chars} characters")

with right_col:
    st.subheader("🎯 Translated Output")
    default_idx = lang_names.index("Urdu") if "Urdu" in lang_names else 0
    target_lang = st.selectbox("To Language:", lang_names, index=default_idx)

    if st.button("🚀 Launch Translation", type="primary", use_container_width=True):
        if not input_text.strip():
            st.warning("⚠️ Oops! Please type something or pick a sample transmission from Mission Control.")
        else:
            with st.spinner("🛰️ Beaming translation across the cosmos..."):
                src_code = "auto" if source_lang == "Auto-Detect" else supported_langs[source_lang.lower()]
                tgt_code = supported_langs[target_lang.lower()]
                translated_text = None

                # Primary Engine: Google Translator
                try:
                    translated_text = GoogleTranslator(source=src_code, target=tgt_code).translate(input_text)
                except Exception:
                    # Automatic Backup Engine: MyMemory Translator (uses full language names like 'english', 'urdu')
                    try:
                        backup_src = "english" if source_lang == "Auto-Detect" else source_lang.lower()
                        backup_tgt = target_lang.lower()
                        translated_text = MyMemoryTranslator(source=backup_src, target=backup_tgt).translate(input_text)
                    except Exception as e2:
                        st.error(f"❌ Translation failed: {e2}")

                if translated_text:
                    st.session_state.history.append({
                        "target": target_lang,
                        "translated": translated_text
                    })
                    st.balloons()
                    st.success(translated_text)
                    st.caption("📋 Click the copy icon on the top-right of the box below:")
                    st.code(translated_text, language=None)

                    # Text-to-Speech Audio Player
                    try:
                        tts = gTTS(text=translated_text, lang=tgt_code)
                        audio_fp = io.BytesIO()
                        tts.write_to_fp(audio_fp)
                        st.markdown("🔊 **Listen to Voice Transmission:**")
                        st.audio(audio_fp, format="audio/mp3")
                    except Exception:
                        st.info("🔇 Audio playback isn't supported for this specific language yet.")

