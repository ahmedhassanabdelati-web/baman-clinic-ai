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
    layout="wide",
    initial_sidebar_state="collapsed",
)

# تنسيق RTL متوافق مع الموبايل بدون كسر الـ Sidebar
st.markdown(
    """
    <style>
    html, body, [data-testid="stAppViewContainer"] {
        overflow-x: hidden;
        max-width: 100vw;
    }

    .stApp [data-testid="stMarkdownContainer"],
    .stChatMessage,
    .stChatMessage p,
    .stChatMessage li,
    .stChatInput textarea {
        direction: rtl;
        text-align: right;
        unicode-bidi: plaintext;
    }

    section[data-testid="stSidebar"] {
        direction: rtl;
        text-align: right;
        min-width: 250px !important;
        max-width: 85vw !important;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 5rem;
    }

    @media (max-width: 768px) {
        .block-container {
            padding-left: 0.9rem !important;
            padding-right: 0.9rem !important;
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

# القائمة الجانبية (Sidebar)
with st.sidebar:
    st.title("لوحة التحكم")
    st.caption("B'Aman Clinic AI")
    if st.button("مسح المحادثة", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.subheader("أسئلة سريعة")
    quick_questions = [
        "ما هي العيادات المتاحة؟",
        "ما هي مواعيد العمل؟",
        "كيف يمكنني حجز موعد؟",
    ]
    for q in quick_questions:
        if st.button(q, key=f"q_{q}", use_container_width=True):
            st.session_state.pending_prompt = q
            st.rerun()

st.title("🏥 بأمان كلينك AI")
st.caption("مساعد ذكي للاستفسار عن العيادات، الخدمات، والمواعيد.")

if not api_key:
    st.error("مفتاح GEMINI_API_KEY غير مضبوط. أضفه في Streamlit Secrets أو ملف .env.")
    st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "أهلًا بك في عيادة بأمان. كيف يمكنني مساعدتك اليوم؟",
        }
    ]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input("اسأل عن مواعيد أو خدمات العيادة...")
if "pending_prompt" in st.session_state and st.session_state.pending_prompt:
    prompt = st.session_state.pending_prompt
    st.session_state.pending_prompt = None

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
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

    with st.chat_message("assistant"):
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