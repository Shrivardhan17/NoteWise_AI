# voice_summary.py
# Generates an audio MP3 of the summary using gTTS (Google Text-to-Speech, free, no API key needed)
import io
from gtts import gTTS

LANG_CODE_MAP = {
    "English": "en", "Hindi": "hi", "Tamil": "ta", "Spanish": "es",
    "French": "fr", "German": "de", "Japanese": "ja", "Chinese (Simplified)": "zh-CN",
    "Arabic": "ar", "Portuguese": "pt", "Korean": "ko", "Russian": "ru", "Italian": "it"
}

def text_to_speech(text, language="English"):
    lang_code = LANG_CODE_MAP.get(language, "en")
    tts = gTTS(text=text[:3000], lang=lang_code, slow=False)
    buf = io.BytesIO()
    tts.write_to_fp(buf)
    buf.seek(0)
    return buf
