# -*- coding: utf-8 -*-
"""
EduChat AI - Assistant Pedagogique Intelligent
"""
import warnings
warnings.filterwarnings("ignore")
import os
os.environ["TOKENIZERS_PARALLELISM"] = "false"

import base64
import streamlit as st
from utils.pdf_processor import extract_text_from_pdf
from utils.rag_engine import RAGEngine
from utils.llm_client import LLMClient
from utils.quiz_generator import QuizGenerator
from utils.flashcard_generator import FlashcardGenerator
from utils.session_manager import init_session_state


def get_image_base64(image_path: str) -> str:
    try:
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    except Exception:
        return ""


st.set_page_config(
    page_title="EduChat AI",
    page_icon="assets/logo.png" if os.path.exists("assets/logo.png") else "🌸",
    layout="wide",
    initial_sidebar_state="expanded",
)

with open("assets/style.css", encoding="utf-8") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

init_session_state()

@st.cache_resource(show_spinner=False)
def get_rag_engine():
    return RAGEngine()

@st.cache_resource(show_spinner=False)
def get_llm_client():
    return LLMClient()

rag_engine = get_rag_engine()
llm_client = get_llm_client()
quiz_gen   = QuizGenerator(llm_client)
fc_gen     = FlashcardGenerator(llm_client)

# Images en base64
logo_b64      = get_image_base64("assets/logo.png")
chat_icon_b64 = get_image_base64("assets/chat_icon.png")
quiz_icon_b64 = get_image_base64("assets/quiz_icon.png")
flash_icon_b64= get_image_base64("assets/flash_icon.png")
user_b64      = get_image_base64("assets/user.jpg") or get_image_base64("assets/user.png")

logo_tag = (
    f'<img src="data:image/png;base64,{logo_b64}" class="logo-img">'
    if logo_b64 else '<span style="font-size:2.8rem;">🌸</span>'
)
user_tag = (
    f'<img src="data:image/jpeg;base64,{user_b64}" '
    f'style="width:38px;height:38px;border-radius:50%;object-fit:cover;'
    f'border:2px solid #8a5dc7;flex-shrink:0;">'
    if user_b64 else '<div class="message-avatar user-avatar">👤</div>'
)

def img_tag(b64: str, alt: str, cls: str = "feature-img") -> str:
    if b64:
        return f'<img src="data:image/png;base64,{b64}" alt="{alt}" class="{cls}">'
    return f'<span style="font-size:2.4rem;">✨</span>'

# ═══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown(f"""
    <div class="sidebar-header">
        <div class="sidebar-logo">{logo_tag}</div>
        <div>
            <div class="logo-title">EduChat AI</div>
            <div class="logo-sub">Assistant Pedagogique</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section-title">Document PDF</div>', unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        "Importer un PDF",
        type=["pdf"],
        help="Chargez votre cours, manuel ou document de revision",
        label_visibility="collapsed",
    )

    if uploaded_file is not None:
        if (
            st.session_state.get("current_file") != uploaded_file.name
            or not st.session_state.get("pdf_processed")
        ):
            with st.spinner("Analyse du document..."):
                try:
                    raw_text = extract_text_from_pdf(uploaded_file)
                    if not raw_text.strip():
                        st.error("Le PDF semble vide ou non extractible.")
                    else:
                        rag_engine.process_document(raw_text)
                        st.session_state["pdf_processed"]  = True
                        st.session_state["current_file"]   = uploaded_file.name
                        st.session_state["raw_text"]       = raw_text
                        st.session_state["chat_history"]   = []
                        st.session_state["quiz_data"]      = None
                        st.session_state["flashcard_data"] = None
                        st.success("Document pret !")
                except Exception as e:
                    st.error(f"Erreur : {e}")

    if st.session_state.get("pdf_processed"):
        st.markdown('<div class="doc-badge">Document actif</div>', unsafe_allow_html=True)
        st.caption(f"{st.session_state.get('current_file', '')}")
        st.session_state["top_k"] = 6
        st.markdown("---")
        if st.button("Reinitialiser la session", use_container_width=True):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

    st.markdown("---")
    st.markdown("""
    <div class="sidebar-footer">
        <b>EduChat AI</b> v1.0<br>
        <em>Ferdaous Chelbi</em>
    </div>
    """, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE ACCUEIL
# ═══════════════════════════════════════════════════════════════════════════════
if not st.session_state.get("pdf_processed"):

    # Hero
    st.markdown(f"""
    <div class="hero-container">
        <div class="hero-logo">{logo_tag}</div>
        <h1 class="hero-title">EduChat AI</h1>
        <p style="text-align:center;color:#a99dc8;font-size:1.1rem;margin-top:8px;margin-bottom:40px;">Votre assistant pédagogique intelligent</p>
        <div class="hero-flowers">✿ &nbsp; 🌸 &nbsp; ✿ &nbsp; 🌿 &nbsp; ✿ &nbsp; 🌸 &nbsp; ✿</div>
    </div>
    """, unsafe_allow_html=True)

    # Illustration feminine decorative
    st.markdown("""
    <div class="deco-banner">
        <div class="deco-item">
            <div class="deco-dot"></div>
            <div class="deco-line"></div>
        </div>
        <div class="deco-text">Intelligence Artificielle &nbsp;·&nbsp; Pedagogie &nbsp;·&nbsp; Innovation</div>
        <div class="deco-item">
            <div class="deco-line"></div>
            <div class="deco-dot"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Feature cards avec images
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""
        <div class="feature-card">
            <div class="feature-img-wrap">
                {img_tag(chat_icon_b64, "Chat")}
            </div>
            <h3>Chat PDF Intelligent</h3>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="feature-card">
            <div class="feature-img-wrap">
                {img_tag(quiz_icon_b64, "Quiz")}
            </div>
            <h3>Quiz Automatique</h3>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="feature-card">
            <div class="feature-img-wrap">
                {img_tag(flash_icon_b64, "Flashcards")}
            </div>
            <h3>Flashcards IA</h3>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div class="upload-hint" id="upload-hint-cta" onclick="openSidebar()" style="cursor:pointer;">
        Importez un PDF dans la barre laterale pour commencer
    </div>
    <script>
    function openSidebar() {
        // Find and click the sidebar toggle/expand button
        var btns = window.parent.document.querySelectorAll(
            '[data-testid="stSidebarCollapsedControl"] button, ' +
            '[data-testid="collapsedControl"] button, ' +
            'button[aria-label="Open sidebar"], ' +
            'button[aria-label="Ouvrir la barre laterale"]'
        );
        if (btns.length > 0) {
            btns[0].click();
        } else {
            // Sidebar already open — scroll to file uploader
            var uploader = window.parent.document.querySelector('[data-testid="stFileUploader"]');
            if (uploader) uploader.scrollIntoView({behavior: "smooth"});
        }
    }
    </script>
    """, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# ONGLETS
# ═══════════════════════════════════════════════════════════════════════════════
else:
    tab1, tab2, tab3 = st.tabs(["Chat", "Quiz", "Flashcards"])

    with tab1:
        st.markdown('<div class="tab-header"><h2>💬 Chat avec votre document</h2></div>', unsafe_allow_html=True)

        with st.container():
            if not st.session_state["chat_history"]:
                st.markdown(f"""
                <div class="empty-chat">
                    <div style="margin-bottom:12px;">{img_tag(chat_icon_b64, "chat", "empty-chat-img")}</div>
                    <p>Bonjour ! Je suis votre assistant pedagogique EduChat AI.<br>
                    Posez-moi n'importe quelle question sur votre document.</p>
                </div>
                """, unsafe_allow_html=True)
            else:
                for msg in st.session_state["chat_history"]:
                    if msg["role"] == "user":
                        st.markdown(f"""
                        <div class="message-user">
                            <div class="message-content">{msg["content"]}</div>
                            {user_tag}
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        bot_img = img_tag(chat_icon_b64, "bot", "bot-msg-img")
                        st.markdown(f"""
                        <div class="message-assistant">
                            <div class="bot-avatar-wrap">{bot_img}</div>
                            <div class="message-content">{msg["content"]}</div>
                        </div>
                        """, unsafe_allow_html=True)

        with st.form("chat_form", clear_on_submit=True):
            col_input, col_btn = st.columns([5, 1])
            with col_input:
                user_question = st.text_input(
                    "Votre question",
                    placeholder="Ex : Explique-moi le concept de backpropagation...",
                    label_visibility="collapsed",
                )
            with col_btn:
                submitted = st.form_submit_button("Envoyer", use_container_width=True)

        if submitted and user_question.strip():
            st.session_state["chat_history"].append({"role": "user", "content": user_question})
            with st.spinner("Recherche dans le document..."):
                try:
                    context  = rag_engine.retrieve(user_question, top_k=st.session_state.get("top_k", 6))
                    response = llm_client.chat(
                        question=user_question,
                        context=context,
                        history=st.session_state["chat_history"][:-1],
                    )
                    st.session_state["chat_history"].append({"role": "assistant", "content": response})
                except Exception as e:
                    st.error(f"Erreur : {e}")
            st.rerun()

        if st.session_state["chat_history"]:
            if st.button("Effacer la conversation"):
                st.session_state["chat_history"] = []
                st.rerun()

    with tab2:
        st.markdown(f"""
        <div class="tab-header">
            <div class="tab-header-img">{img_tag(quiz_icon_b64, "quiz", "tab-icon-img")}</div>
            <h2>Quiz Automatique</h2>
        </div>
        """, unsafe_allow_html=True)

        col_a, col_b = st.columns([3, 1])
        with col_a:
            num_questions = st.slider("Nombre de questions", 3, 10, 5)
        with col_b:
            generate_quiz = st.button("Generer le Quiz", use_container_width=True)

        if generate_quiz:
            with st.spinner("Generation du quiz en cours..."):
                try:
                    context   = rag_engine.retrieve("concepts importants resume cles", top_k=8)
                    quiz_data = quiz_gen.generate(context, num_questions)
                    st.session_state["quiz_data"]      = quiz_data
                    st.session_state["quiz_answers"]   = {}
                    st.session_state["quiz_submitted"] = False
                except Exception as e:
                    st.error(f"Erreur de generation du quiz : {e}")

        if st.session_state.get("quiz_data"):
            quiz           = st.session_state["quiz_data"]
            submitted_quiz = st.session_state.get("quiz_submitted", False)

            for i, q in enumerate(quiz):
                st.markdown(f"""
                <div class="quiz-question">
                    <span class="question-number">Q{i+1}</span>
                    <span class="question-text">{q['question']}</span>
                </div>
                """, unsafe_allow_html=True)

                if not submitted_quiz:
                    choice = st.radio(
                        f"Reponse Q{i+1}",
                        options=q["options"],
                        key=f"quiz_q{i}",
                        label_visibility="collapsed",
                    )
                    st.session_state["quiz_answers"][i] = choice
                else:
                    user_ans = st.session_state["quiz_answers"].get(i, "")
                    for opt in q["options"]:
                        if opt == q["correct_answer"]:
                            icon = "✅"
                        elif opt == user_ans and opt != q["correct_answer"]:
                            icon = "❌"
                        else:
                            icon = "⬜"
                        st.markdown(f"<div class='quiz-option'>{icon} {opt}</div>", unsafe_allow_html=True)
                    st.markdown(f"""
                    <div class="quiz-explanation">
                        💡 <b>Explication :</b> {q.get('explanation', '')}
                    </div>
                    """, unsafe_allow_html=True)

            if not submitted_quiz:
                if st.button("Soumettre mes reponses", use_container_width=True):
                    st.session_state["quiz_submitted"] = True
                    st.rerun()
            else:
                correct = sum(
                    1 for i, q in enumerate(quiz)
                    if st.session_state["quiz_answers"].get(i) == q["correct_answer"]
                )
                total = len(quiz)
                pct   = round(correct / total * 100)
                emoji = "🏆" if pct >= 80 else "👍" if pct >= 60 else "📚"
                st.markdown(f"""
                <div class="score-card">
                    <div class="score-emoji">{emoji}</div>
                    <div class="score-text">Score : {correct}/{total} — {pct}%</div>
                </div>
                """, unsafe_allow_html=True)
                if st.button("Nouveau Quiz"):
                    st.session_state["quiz_data"]      = None
                    st.session_state["quiz_answers"]   = {}
                    st.session_state["quiz_submitted"] = False
                    st.rerun()

    with tab3:
        st.markdown(f"""
        <div class="tab-header">
            <div class="tab-header-img">{img_tag(flash_icon_b64, "flashcards", "tab-icon-img")}</div>
            <h2>Flashcards de Revision</h2>
        </div>
        """, unsafe_allow_html=True)

        col_x, col_y = st.columns([3, 1])
        with col_x:
            num_cards = st.slider("Nombre de flashcards", 5, 20, 10)
        with col_y:
            generate_fc = st.button("Generer", use_container_width=True)

        if generate_fc:
            with st.spinner("Creation des flashcards..."):
                try:
                    context = rag_engine.retrieve("definitions concepts termes cles", top_k=8)
                    fc_data = fc_gen.generate(context, num_cards)
                    st.session_state["flashcard_data"] = fc_data
                    st.session_state["fc_index"]       = 0
                    st.session_state["fc_flipped"]     = False
                except Exception as e:
                    st.error(f"Erreur : {e}")

        if st.session_state.get("flashcard_data"):
            cards   = st.session_state["flashcard_data"]
            idx     = st.session_state.get("fc_index", 0)
            flipped = st.session_state.get("fc_flipped", False)
            card    = cards[idx]

            st.progress((idx + 1) / len(cards))
            st.caption(f"Carte {idx + 1} / {len(cards)}")

            if not flipped:
                st.markdown(f"""
                <div class="flashcard front">
                    <div class="fc-top-img">{img_tag(flash_icon_b64, "fc", "fc-icon-img")}</div>
                    <div class="fc-label">QUESTION</div>
                    <div class="fc-content">{card['question']}</div>
                    <div class="fc-hint">Cliquez sur Reveler pour voir la reponse</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="flashcard back">
                    <div class="fc-label">REPONSE</div>
                    <div class="fc-content">{card['answer']}</div>
                </div>
                """, unsafe_allow_html=True)

            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("Precedente", disabled=idx == 0, use_container_width=True):
                    st.session_state["fc_index"]   = idx - 1
                    st.session_state["fc_flipped"] = False
                    st.rerun()
            with col2:
                btn_label = "Masquer" if flipped else "Reveler"
                if st.button(btn_label, use_container_width=True):
                    st.session_state["fc_flipped"] = not flipped
                    st.rerun()
            with col3:
                if st.button("Suivante", disabled=idx == len(cards) - 1, use_container_width=True):
                    st.session_state["fc_index"]   = idx + 1
                    st.session_state["fc_flipped"] = False
                    st.rerun()

            if st.button("Melanger les cartes"):
                import random
                random.shuffle(st.session_state["flashcard_data"])
                st.session_state["fc_index"]   = 0
                st.session_state["fc_flipped"] = False
                st.rerun()
