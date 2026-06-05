import streamlit as st
import tempfile

from modules.pdf_processor      import extract_text
from modules.summarizer         import summarize_notes
from modules.quiz_generator     import generate_mcq
from modules.chat_pdf           import build_index, search_chunks
from modules.chat_engine        import answer_question
from modules.flashcard_generator import generate_flashcards
from modules.ppt_generator      import generate_slide_content, build_pptx
from modules.export_pdf         import create_summary_pdf, create_flashcards_pdf
from modules.voice_summary      import text_to_speech

# ─────────────────────────────────────────
# Page Config
# ─────────────────────────────────────────
st.set_page_config(
    page_title="NoteWise AI",
    page_icon="📚",
    layout="wide"
)

# ─────────────────────────────────────────
# Custom CSS — dark sleek theme
# ─────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=DM+Sans:wght@300;400;500&family=DM+Mono:wght@400;500&display=swap');

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }

.stApp { background: #0a0a0f; color: #e8e8f0; }

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #111118 !important;
    border-right: 1px solid #2a2a3a;
}

/* Headers */
h1 { font-family: 'Syne', sans-serif !important; font-size: 2rem !important;
     background: linear-gradient(90deg, #7c6dfa, #fa6d9a);
     -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
h2, h3 { color: #6dfac8 !important; font-family: 'Syne', sans-serif !important; }

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #7c6dfa, #9d8ffc) !important;
    color: white !important; border: none !important;
    border-radius: 10px !important; font-weight: 600 !important;
    padding: 0.5rem 1.2rem !important; font-family: 'DM Sans', sans-serif !important;
    transition: all 0.2s !important;
}
.stButton > button:hover { opacity: 0.88 !important; transform: translateY(-1px) !important; }

/* Download buttons */
.stDownloadButton > button {
    background: #16161f !important; border: 1px solid #2a2a3a !important;
    color: #6dfac8 !important; border-radius: 10px !important;
}
.stDownloadButton > button:hover { border-color: #6dfac8 !important; }

/* Inputs */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stSelectbox > div > div { background: #16161f !important; border: 1px solid #2a2a3a !important; color: #e8e8f0 !important; border-radius: 10px !important; }

/* Tabs */
.stTabs [data-baseweb="tab-list"] { background: #111118; border-radius: 12px; padding: 4px; gap: 4px; border: 1px solid #2a2a3a; }
.stTabs [data-baseweb="tab"] { background: transparent; color: #7878a0; border-radius: 8px; font-family: 'DM Sans', sans-serif; font-size: 14px; }
.stTabs [aria-selected="true"] { background: #16161f !important; color: #e8e8f0 !important; border: 1px solid #2a2a3a !important; }

/* Cards */
.nw-card {
    background: #16161f;
    border: 1px solid #2a2a3a;
    border-radius: 16px;
    padding: 20px;
    margin-bottom: 14px;
    position: relative;
    overflow: hidden;
}
.nw-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, #7c6dfa, #fa6d9a, #6dfac8);
}

/* Flashcards */
.fc-front { background: #1a1a2a; border: 1px solid #2a2a3a; border-radius: 12px;
            padding: 16px; margin-bottom: 6px; }
.fc-back  { background: rgba(109,250,200,0.07); border: 1px solid rgba(109,250,200,0.2);
            border-radius: 12px; padding: 16px; color: #6dfac8; }
.fc-label { font-family: 'DM Mono', monospace; font-size: 10px; color: #7878a0;
            letter-spacing: 1px; margin-bottom: 6px; }

/* Slide thumb */
.slide-thumb { background: #1a1a2a; border: 1px solid #2a2a3a; border-radius: 12px;
               padding: 16px; margin-bottom: 10px; position: relative; }
.slide-thumb::before { content: ''; position: absolute; top:0; left:0; right:0;
                        height: 3px; background: linear-gradient(90deg,#7c6dfa,#fa6d9a); border-radius:12px 12px 0 0; }
.slide-num  { font-family:'DM Mono',monospace; font-size:10px; color:#7878a0; margin-bottom:6px; }
.slide-title { color: #7c6dfa; font-weight: 600; font-size: 14px; margin-bottom: 6px; }
.slide-bullet { color: #b0b0cc; font-size: 12px; line-height: 1.6; }

/* Badge */
.badge { display:inline-block; padding:2px 10px; border-radius:6px; font-family:'DM Mono',monospace;
         font-size:11px; background:rgba(109,250,200,0.1); color:#6dfac8;
         border:1px solid rgba(109,250,200,0.2); margin-left:8px; }

/* Spinner + alerts */
div[data-testid="stSpinner"] { color: #7c6dfa; }
.stSuccess { background: rgba(109,250,200,0.1) !important; border:1px solid rgba(109,250,200,0.3) !important; border-radius:10px !important; }
.stWarning { background: rgba(250,200,109,0.1) !important; border:1px solid rgba(250,200,109,0.3) !important; border-radius:10px !important; }
.stError   { background: rgba(250,109,154,0.1) !important; border:1px solid rgba(250,109,154,0.3) !important; border-radius:10px !important; }

/* Radio */
.stRadio > div { gap: 8px; }
.stRadio label { color: #b0b0cc !important; }

/* Divider */
hr { border-color: #2a2a3a !important; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────
# Session State Init
# ─────────────────────────────────────────
defaults = {
    "summary": "", "quiz": None, "faiss_index": None,
    "chunks": None, "pdf_text": "", "flashcards": None,
    "slides_data": None, "language": "English"
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ─────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📚 NoteWise AI")
    st.markdown('<span class="badge">⚡ Groq Cloud</span>', unsafe_allow_html=True)
    st.markdown("**Model:** `llama-3.3-70b-versatile`")
    st.divider()

    st.markdown("### 🌐 Multilingual Output")
    language = st.selectbox(
        "Select output language",
        ["English","Hindi","Tamil","Spanish","French","German",
         "Japanese","Chinese (Simplified)","Arabic","Portuguese","Korean","Russian","Italian"],
        key="language"
    )

    st.divider()
    st.markdown("### 📋 Features")
    st.markdown("""
- 📄 PDF Upload & Text Extraction
- 📌 AI Summary (Short / Detailed / Key Points)
- 📝 MCQ Quiz Generator + Scorer
- 💬 Chat With PDF (RAG)
- 🧠 Flashcard Generator
- 📊 Auto PPT Generator (.pptx)
- 📄 Export Summary → PDF
- 📄 Export Flashcards → PDF
- 🎤 Voice Summary (MP3)
- 🌐 Multilingual (13 languages)
    """)
    st.divider()
    st.caption("Built with Groq · Streamlit · FAISS · gTTS")

# ─────────────────────────────────────────
# Header
# ─────────────────────────────────────────
st.markdown("# 📚 NoteWise AI")
st.markdown("AI-Powered Notes Summarizer · Quiz Generator · Flashcards · PPT · Chat with PDF")
st.divider()

# ─────────────────────────────────────────
# Upload PDF
# ─────────────────────────────────────────
uploaded_file = st.file_uploader("📎 Upload PDF Notes", type=["pdf"])

if uploaded_file:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(uploaded_file.read())
        pdf_path = tmp.name

    with st.spinner("📖 Extracting text from PDF..."):
        text = extract_text(pdf_path)

    st.session_state.pdf_text = text

    with st.spinner("🔍 Building knowledge base (FAISS)..."):
        index, chunks = build_index(text)
        st.session_state.faiss_index = index
        st.session_state.chunks = chunks

    st.success(f"✅ PDF indexed — {len(text):,} characters extracted")

    with st.expander("📄 Preview extracted text", expanded=False):
        st.text_area("Raw text", text[:3000], height=220)

    st.divider()

    # ─────────────────────────────────────────
    # TABS
    # ─────────────────────────────────────────
    tab_sum, tab_quiz, tab_chat, tab_flash, tab_ppt, tab_voice = st.tabs([
        "📌 Summary",
        "📝 Quiz",
        "💬 Chat with PDF",
        "🧠 Flashcards",
        "📊 PPT Generator",
        "🎤 Voice Summary"
    ])

    # ══════════════════════════════════════
    # TAB 1 — SUMMARY
    # ══════════════════════════════════════
    with tab_sum:
        st.header("📌 AI Summary")

        col1, col2 = st.columns([2, 1])
        with col1:
            summary_type = st.selectbox(
                "Summary type",
                ["short", "detailed", "keypoints"],
                format_func=lambda x: {"short":"📝 Short (200 words)","detailed":"📖 Detailed","keypoints":"🔑 Key Points"}[x]
            )
        with col2:
            st.markdown("<br>", unsafe_allow_html=True)
            gen_btn = st.button("✨ Generate Summary", use_container_width=True)

        if gen_btn:
            with st.spinner("Generating summary with Groq..."):
                st.session_state.summary = summarize_notes(
                    text[:50000], summary_type, st.session_state.language
                )

        if st.session_state.summary:
            st.markdown('<div class="nw-card">', unsafe_allow_html=True)
            st.write(st.session_state.summary)
            st.markdown('</div>', unsafe_allow_html=True)

            c1, c2, c3 = st.columns(3)
            with c1:
                pdf_buf = create_summary_pdf(st.session_state.summary)
                st.download_button(
                    "📄 Export PDF", pdf_buf, "NoteWise-Summary.pdf",
                    "application/pdf", use_container_width=True
                )
            with c2:
                st.download_button(
                    "📋 Download .txt", st.session_state.summary,
                    "summary.txt", "text/plain", use_container_width=True
                )
            with c3:
                st.info(f"Language: {st.session_state.language}")

    # ══════════════════════════════════════
    # TAB 2 — QUIZ
    # ══════════════════════════════════════
    with tab_quiz:
        st.header("📝 AI Quiz Generator")

        if st.button("🎯 Generate MCQ Quiz", use_container_width=False):
            with st.spinner("Generating 10 quiz questions with Groq..."):
                st.session_state.quiz = generate_mcq(text[:30000], st.session_state.language)

        if st.session_state.quiz:
            quiz = st.session_state.quiz
            st.markdown(f"**{len(quiz)} questions generated** · Select your answers below")
            st.divider()

            user_answers = []
            for i, q in enumerate(quiz):
                st.markdown(f"**Q{i+1}.** {q['question']}")
                ans = st.radio("", q["options"], key=f"q_{i}", label_visibility="collapsed")
                user_answers.append(ans)
                st.markdown("")

            if st.button("🏁 Submit Quiz"):
                score = sum(1 for i, q in enumerate(quiz) if user_answers[i] == q["answer"])
                pct = round(score / len(quiz) * 100)
                if pct >= 80:
                    st.success(f"🎯 Score: {score}/{len(quiz)} ({pct}%) — Excellent!")
                elif pct >= 50:
                    st.warning(f"🎯 Score: {score}/{len(quiz)} ({pct}%) — Good effort!")
                else:
                    st.error(f"🎯 Score: {score}/{len(quiz)} ({pct}%) — Keep studying!")

                st.subheader("Correct Answers")
                for i, q in enumerate(quiz):
                    icon = "✅" if user_answers[i] == q["answer"] else "❌"
                    st.markdown(f"{icon} **Q{i+1}.** {q['question']}")
                    st.markdown(f"&nbsp;&nbsp;&nbsp;**Correct:** {q['answer']}")
                    st.divider()

    # ══════════════════════════════════════
    # TAB 3 — CHAT WITH PDF
    # ══════════════════════════════════════
    with tab_chat:
        st.header("💬 Chat With PDF")
        st.caption("Ask anything from your uploaded notes. Answers come from your document only.")

        question = st.text_input("🔍 Your question", placeholder="What is the main topic of these notes?")

        if st.button("💬 Get Answer"):
            if not question.strip():
                st.warning("Please enter a question.")
            else:
                with st.spinner("Searching notes and generating answer..."):
                    context = search_chunks(question, st.session_state.faiss_index, st.session_state.chunks)
                    answer = answer_question(question, context, st.session_state.language)

                st.markdown('<div class="nw-card">', unsafe_allow_html=True)
                st.markdown(f"**Answer:** {answer}")
                st.markdown('</div>', unsafe_allow_html=True)

    # ══════════════════════════════════════
    # TAB 4 — FLASHCARDS
    # ══════════════════════════════════════
    with tab_flash:
        st.header("🧠 Flashcard Generator")

        if st.button("🧠 Generate Flashcards", use_container_width=False):
            with st.spinner("Generating flashcards with Groq..."):
                st.session_state.flashcards = generate_flashcards(text[:25000], st.session_state.language)

        if st.session_state.flashcards:
            cards = st.session_state.flashcards
            st.markdown(f"**{len(cards)} flashcards** — expand each to see the answer")

            for i, card in enumerate(cards):
                with st.expander(f"Card {i+1}: {card.get('front','')[:80]}"):
                    st.markdown(f'<div class="fc-front"><div class="fc-label">QUESTION</div>{card.get("front","")}</div>', unsafe_allow_html=True)
                    st.markdown(f'<div class="fc-back"><div class="fc-label">ANSWER</div>{card.get("back","")}</div>', unsafe_allow_html=True)

            st.divider()
            fc_pdf_buf = create_flashcards_pdf(cards)
            st.download_button(
                "📄 Export Flashcards as PDF", fc_pdf_buf,
                "NoteWise-Flashcards.pdf", "application/pdf"
            )

    # ══════════════════════════════════════
    # TAB 5 — PPT GENERATOR
    # ══════════════════════════════════════
    with tab_ppt:
        st.header("📊 Auto PPT Generator")
        st.caption("Generates a styled dark-theme .pptx presentation from your notes.")

        if st.button("📊 Generate Presentation", use_container_width=False):
            with st.spinner("Planning slides with Groq..."):
                st.session_state.slides_data = generate_slide_content(text[:25000], st.session_state.language)

        if st.session_state.slides_data:
            slides = st.session_state.slides_data
            st.markdown(f"**{len(slides)} slides generated** — preview below")

            # Preview grid
            cols = st.columns(3)
            for i, s in enumerate(slides):
                with cols[i % 3]:
                    bullets_html = "".join(f"<div>▸ {b}</div>" for b in s.get("bullets", [])[:3])
                    st.markdown(f"""
                    <div class="slide-thumb">
                        <div class="slide-num">SLIDE {i+1}</div>
                        <div class="slide-title">{s.get('title','')}</div>
                        <div class="slide-bullet">{bullets_html}</div>
                    </div>""", unsafe_allow_html=True)

            st.divider()
            with st.spinner("Building .pptx file..."):
                pptx_buf = build_pptx(slides)

            st.download_button(
                "📊 Download .pptx", pptx_buf,
                "NoteWise-Presentation.pptx",
                "application/vnd.openxmlformats-officedocument.presentationml.presentation",
                use_container_width=False
            )

    # ══════════════════════════════════════
    # TAB 6 — VOICE SUMMARY
    # ══════════════════════════════════════
    with tab_voice:
        st.header("🎤 Voice Summary")
        st.caption("Converts your AI summary to speech (MP3). Supports 13 languages via gTTS.")

        if not st.session_state.summary:
            st.info("💡 Generate a Summary first (in the Summary tab), then come here to listen.")
        else:
            preview_len = 300
            st.markdown("**Summary preview (first 300 chars):**")
            st.markdown(f'<div class="nw-card">{st.session_state.summary[:preview_len]}{"..." if len(st.session_state.summary) > preview_len else ""}</div>', unsafe_allow_html=True)

            c1, c2 = st.columns(2)
            with c1:
                voice_lang = st.selectbox("Voice language", [st.session_state.language] + [
                    l for l in ["English","Hindi","Tamil","Spanish","French","German",
                                "Japanese","Chinese (Simplified)","Arabic","Portuguese","Korean","Russian","Italian"]
                    if l != st.session_state.language
                ], key="voice_lang_sel")
            with c2:
                st.markdown("<br>", unsafe_allow_html=True)
                gen_voice = st.button("🎤 Generate Voice MP3", use_container_width=True)

            if gen_voice:
                with st.spinner("Generating speech audio..."):
                    audio_buf = text_to_speech(st.session_state.summary, voice_lang)

                st.audio(audio_buf, format="audio/mp3")
                st.download_button(
                    "⬇ Download MP3", audio_buf,
                    "NoteWise-VoiceSummary.mp3", "audio/mp3"
                )
                st.success("✅ Audio ready! Press play above or download.")

else:
    # Landing placeholder
    st.markdown("""
    <div style="text-align:center; padding: 60px 20px;">
        <div style="font-size:64px;">📚</div>
        <h2 style="color:#7c6dfa; font-family:'Syne',sans-serif; margin-top:16px;">Upload a PDF to get started</h2>
        <p style="color:#7878a0; margin-top:8px; font-size:15px;">
            NoteWise AI will summarize, quiz, chat, create flashcards, generate a PPT, and read your notes aloud.
        </p>
        <div style="margin-top:32px; display:flex; justify-content:center; gap:16px; flex-wrap:wrap;">
            <span style="background:#16161f;border:1px solid #2a2a3a;border-radius:10px;padding:10px 18px;font-size:13px;">📌 AI Summary</span>
            <span style="background:#16161f;border:1px solid #2a2a3a;border-radius:10px;padding:10px 18px;font-size:13px;">📝 MCQ Quiz</span>
            <span style="background:#16161f;border:1px solid #2a2a3a;border-radius:10px;padding:10px 18px;font-size:13px;">💬 Chat with PDF</span>
            <span style="background:#16161f;border:1px solid #2a2a3a;border-radius:10px;padding:10px 18px;font-size:13px;">🧠 Flashcards</span>
            <span style="background:#16161f;border:1px solid #2a2a3a;border-radius:10px;padding:10px 18px;font-size:13px;">📊 Auto PPT</span>
            <span style="background:#16161f;border:1px solid #2a2a3a;border-radius:10px;padding:10px 18px;font-size:13px;">🎤 Voice MP3</span>
            <span style="background:#16161f;border:1px solid #2a2a3a;border-radius:10px;padding:10px 18px;font-size:13px;">🌐 13 Languages</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
