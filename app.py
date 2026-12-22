import os
from pathlib import Path
import streamlit as st

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from google import genai

st.set_page_config(
    page_title="بأمان كلينك AI",
    page_icon="🏥",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# تصميم طبي احترافي متجاوب مع الموبايل (RTL بدون Sidebar)
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700&display=swap');

    /* إخفاء الـ Sidebar بالكامل وشريط Streamlit العلوي المزعج قدر الإمكان */
    [data-testid="stSidebar"],
    [data-testid="collapsedControl"],
    button[kind="header"] {
        display: none !important;
    }

    html, body, [data-testid="stAppViewContainer"] {
        font-family: 'Cairo', sans-serif !important;
        background: linear-gradient(180deg, #f4f8f7 0%, #eef4f6 100%) !important;
        overflow-x: hidden !important;
        max-width: 100vw !important;
    }

    .block-container {
        max-width: 840px !important;
        padding-top: 1.25rem !important;
        padding-bottom: 6.5rem !important;
    }

    /* هيدر العيادة الاحترافي */
    .clinic-header {
        background: linear-gradient(135deg, #0f5c6e 0%, #1b8a7a 100%);
        color: #ffffff;
        padding: 1.25rem 1.4rem;
        border-radius: 18px;
        box-shadow: 0 10px 26px rgba(15, 92, 110, 0.16);
        margin-bottom: 1.1rem;
        direction: rtl;
        text-align: right;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        border: 1px solid rgba(255, 255, 255, 0.18);
    }

    .clinic-title {
        font-size: 1.35rem;
        font-weight: 700;
        margin: 0 0 0.25rem 0;
        line-height: 1.3;
    }

    .clinic-subtitle {
        font-size: 0.88rem;
        opacity: 0.92;
        margin: 0;
        line-height: 1.45;
    }

    .status-badge {
        background: rgba(255, 255, 255, 0.16);
        border: 1px solid rgba(255, 255, 255, 0.28);
        color: #ffffff;
        padding: 0.35rem 0.75rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        white-space: nowrap;
    }

    /* بطاقات الرسائل */
    .stChatMessage {
        direction: rtl !important;
        text-align: right !important;
        border-radius: 16px !important;
        padding: 0.75rem 1rem !important;
        margin-bottom: 0.65rem !important;
        box-shadow: 0 3px 12px rgba(15, 23, 42, 0.05) !important;
        border: 1px solid rgba(15, 92, 110, 0.08) !important;
    }

    [data-testid="stChatMessageContent"] {
        direction: rtl !important;
        text-align: right !important;
        unicode-bidi: plaintext !important;
    }

    .stApp [data-testid="stMarkdownContainer"],
    .stApp [data-testid="stMarkdownContainer"] p,
    .stApp [data-testid="stMarkdownContainer"] li,
    .stApp [data-testid="stMarkdownContainer"] ol,
    .stApp [data-testid="stMarkdownContainer"] ul {
        direction: rtl !important;
        text-align: right !important;
        unicode-bidi: plaintext !important;
    }

    /* عنوان شريط الاقتراحات فوق شريط البحث */
    .suggestions-label {
        direction: rtl;
        text-align: right;
        font-size: 0.84rem;
        font-weight: 700;
        color: #0f5c6e;
        margin: 0.85rem 0 0.45rem 0;
    }

    /* أزرار الاقتراحات */
    .stButton > button {
        direction: rtl !important;
        text-align: center !important;
        background-color: #ffffff !important;
        color: #0f5c6e !important;
        border: 1px solid #cfe0e3 !important;
        border-radius: 12px !important;
        padding: 0.55rem 0.75rem !important;
        font-weight: 600 !important;
        font-size: 0.86rem !important;
        white-space: normal !important;
        height: auto !important;
        min-height: 2.7rem !important;
        box-shadow: 0 2px 6px rgba(15, 92, 110, 0.05) !important;
        transition: all 0.18s ease !important;
    }

    .stButton > button:hover {
        background-color: #e9f4f3 !important;
        border-color: #1b8a7a !important;
        transform: translateY(-1px);
    }

    /* شريط الإدخال السفلي */
    [data-testid="stChatInput"] textarea {
        direction: rtl !important;
        text-align: right !important;
        unicode-bidi: plaintext !important;
        font-family: 'Cairo', sans-serif !important;
    }

    .clinic-footer {
        direction: rtl;
        text-align: center;
        color: #5b6b73;
        font-size: 0.78rem;
        margin-top: 0.6rem;
    }

    @media (max-width: 768px) {
        .block-container {
            padding-left: 0.75rem !important;
            padding-right: 0.75rem !important;
        }
        .clinic-header {
            flex-direction: column;
            align-items: flex-start;
            padding: 1rem 1.05rem;
        }
        .clinic-title {
            font-size: 1.18rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def get_secret_or_env(key: str, default: str = "") -> str:
    try:
        if key in st.secrets and st.secrets[key]:
            return str(st.secrets[key]).strip()
    except Exception:
        pass
    return os.getenv(key, default).strip()


def load_clinic_info() -> str:
    info_path = Path(__file__).parent / "clinic_info.md"
    if info_path.exists():
        return info_path.read_text(encoding="utf-8")
    return ""


api_key = get_secret_or_env("GEMINI_API_KEY")
model_name = get_secret_or_env("GEMINI_MODEL", "gemini-3.5-flash-lite")
clinic_info = load_clinic_info()

# الهيدر
st.markdown(
    """
    <div class="clinic-header">
        <div>
            <div class="clinic-title">🏥 بأمان كلينك AI</div>
            <p class="clinic-subtitle">مساعد ذكي للاستفسار عن العيادات، التخصصات، مواعيد العمل، وحجز الكشوفات.</p>
        </div>
        <div class="status-badge">● متصل الآن</div>
    </div>
    """,
    unsafe_allow_html=True,
)

if not api_key:
    st.error("مفتاح GEMINI_API_KEY غير مضبوط. أضفه في Streamlit Secrets أو ملف .env.")
    st.stop()

WELCOME_MESSAGE = "أهلًا بك في عيادة بأمان. كيف يمكنني مساعدتك اليوم؟"

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": WELCOME_MESSAGE}]

# عرض المحادثة
for msg in st.session_state.messages:
    avatar = "🩺" if msg["role"] == "assistant" else "👤"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

# الاقتراحات + مسح المحادثة فوق شريط البحث مباشرة
st.markdown('<div class="suggestions-label">اقتراحات سريعة</div>', unsafe_allow_html=True)

quick_questions = [
    "ما هي العيادات المتاحة؟",
    "ما هي مواعيد العمل؟",
    "كيف يمكنني حجز موعد؟",
]

cols = st.columns(len(quick_questions))
for col, q in zip(cols, quick_questions):
    with col:
        if st.button(q, key=f"q_{q}", use_container_width=True):
            st.session_state.pending_prompt = q
            st.rerun()

clear_col, _ = st.columns([1, 2])
with clear_col:
    if st.button("🗑️ مسح المحادثة", key="clear_chat", use_container_width=True):
        st.session_state.messages = [{"role": "assistant", "content": WELCOME_MESSAGE}]
        st.rerun()

prompt = st.chat_input("اسأل عن مواعيد أو خدمات العيادة...")
if "pending_prompt" in st.session_state and st.session_state.pending_prompt:
    prompt = st.session_state.pending_prompt
    st.session_state.pending_prompt = None

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)

    system_instruction = (
        "أنت مساعد ذكي لعيادة بأمان. أجب باللغة العربية بشكل واضح ومنظم ومختصر. "
        "إذا لم تجد معلومة في بيانات العيادة، وضح ذلك بأمانة."
    )
    if clinic_info:
        system_instruction += f"\n\nمعلومات العيادة:\n{clinic_info}"

    conversation_text = "\n".join(
        f"{'المستخدم' if m['role'] == 'user' else 'المساعد'}: {m['content']}"
        for m in st.session_state.messages[-8:]
    )

    with st.chat_message("assistant", avatar="🩺"):
        with st.spinner("جاري إعداد الرد..."):
            try:
                client = genai.Client(api_key=api_key)
                response = client.models.generate_content(
                    model=model_name,
                    contents=conversation_text,
                    config={"system_instruction": system_instruction},
                )
                reply = (response.text or "لم أتمكن من إنشاء رد حاليًا.").strip()
            except Exception as e:
                reply = f"حدث خطأ أثناء الاتصال بالنموذج: {e}"

        st.markdown(reply)
        st.session_state.messages.append({"role": "assistant", "content": reply})

st.markdown(
    '<div class="clinic-footer">تنويه: المعلومات المعروضة إرشادية ولا تغني عن الكشف الطبي المباشر.</div>',
    unsafe_allow_html=True,
)