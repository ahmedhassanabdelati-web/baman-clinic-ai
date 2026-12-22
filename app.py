import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite"
CLINIC_INFO_PATH = BASE_DIR / "clinic_info.md"


def load_clinic_info() -> str:
    if CLINIC_INFO_PATH.exists():
        content = CLINIC_INFO_PATH.read_text(encoding="utf-8").strip()
        if content:
            return content
    return "لا توجد بيانات عيادة مسجلة حاليًا في ملف clinic_info.md."


def get_api_key() -> str:
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key or key == "AIza...":
        return ""
    return key


def ask_gemini(api_key: str, model_name: str, history: list[dict], clinic_info: str) -> str:
    client = genai.Client(api_key=api_key)

    system_instruction = (
        "أنت مساعد عيادة بأمان (B'Aman Clinic AI) الذكي.\n"
        "أجب باللغة العربية بأسلوب واضح ومهذب ومختصر.\n"
        "اعتمد بشكل أساسي على بيانات العيادة المرفقة بالأسفل ولا تختلق معلومات غير موجودة فيها.\n"
        "إذا سأل المستخدم عن معلومة غير موجودة في البيانات، وضح ذلك بأدب واذكر أنك تستطيع مساعدته في البيانات المتوفرة.\n\n"
        "--- بيانات العيادة ---\n"
        f"{clinic_info}"
    )

    contents: list[types.Content] = []
    for msg in history:
        role = "user" if msg["role"] == "user" else "model"
        contents.append(
            types.Content(
                role=role,
                parts=[types.Part.from_text(text=msg["content"])],
            )
        )

    response = client.models.generate_content(
        model=model_name,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=0.3,
        ),
    )

    text = (response.text or "").strip()
    return text if text else "لم أتمكن من إنشاء رد مناسب الآن، جرّب إعادة صياغة السؤال."


st.set_page_config(
    page_title="B'Aman Clinic AI",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        .stApp {
            direction: rtl;
            text-align: right;
            background: linear-gradient(180deg, #f4f8fb 0%, #ffffff 42%);
        }
        .block-container {
            max-width: 960px;
            padding-top: 1.8rem;
            padding-bottom: 5rem;
        }
        .hero-card {
            background: linear-gradient(135deg, #0f4c5c 0%, #1d7874 100%);
            color: #ffffff;
            padding: 22px 26px;
            border-radius: 18px;
            box-shadow: 0 10px 26px rgba(15, 76, 92, 0.14);
            margin-bottom: 18px;
        }
        .hero-card h1 {
            margin: 0 0 6px 0;
            font-size: 1.85rem;
            font-weight: 700;
            color: #ffffff;
        }
        .hero-card p {
            margin: 0;
            font-size: 0.98rem;
            opacity: 0.92;
        }
        [data-testid="stSidebar"] {
            direction: rtl;
            text-align: right;
            background-color: #f8fbfc;
            border-left: 1px solid #e2ecef;
        }
        [data-testid="stChatMessage"] {
            border-radius: 14px;
            padding: 10px 14px;
            margin-bottom: 10px;
            border: 1px solid #e6eef2;
            background-color: #ffffff;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03);
        }
        .stChatInput textarea {
            direction: rtl;
            text-align: right;
            border-radius: 12px;
        }
        .stButton > button {
            width: 100%;
            border-radius: 10px;
            font-weight: 600;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

api_key = get_api_key()
clinic_info = load_clinic_info()

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "أهلًا بك في **عيادة بأمان**. اسألني عن التخصصات، مواعيد العمل، العنوان، أو طرق الحجز.",
        }
    ]

with st.sidebar:
    st.markdown("### لوحة التحكم")
    if api_key:
        st.success("مفتاح Gemini مفعّل")
    else:
        st.warning("ضع مفتاح GEMINI_API_KEY الحقيقي في ملف .env ثم أعد التشغيل.")

    model_name = st.text_input("اسم الموديل", value=DEFAULT_MODEL)
    st.caption(f"ملف البيانات: `{CLINIC_INFO_PATH.name}`")

    with st.expander("معاينة بيانات العيادة"):
        st.markdown(clinic_info)

    if st.button("مسح المحادثة", type="secondary"):
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "تم بدء محادثة جديدة. كيف يمكنني مساعدتك؟",
            }
        ]
        st.rerun()

st.markdown(
    """
    <div class="hero-card">
        <h1>B'Aman Clinic AI</h1>
        <p>مساعد عيادة بأمان الذكي — إجابات فورية مبنية على بيانات العيادة</p>
    </div>
    """,
    unsafe_allow_html=True,
)

quick_cols = st.columns(4)
quick_prompts = [
    ("العيادات", "ما هي العيادات والتخصصات المتاحة؟"),
    ("المواعيد", "ما هي مواعيد العمل؟"),
    ("العنوان", "أين يقع موقع العيادة؟"),
    ("الحجز", "كيف يمكنني الحجز والتواصل؟"),
]

selected_prompt = None
for col, (label, prompt_text) in zip(quick_cols, quick_prompts):
    with col:
        if st.button(label, key=f"quick_{label}"):
            selected_prompt = prompt_text

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

chat_input = st.chat_input("اسأل عن مواعيد أو خدمات العيادة...")
user_prompt = chat_input or selected_prompt

if user_prompt:
    st.session_state.messages.append({"role": "user", "content": user_prompt})
    with st.chat_message("user"):
        st.markdown(user_prompt)

    with st.chat_message("assistant"):
        if not api_key:
            reply = "لم يتم العثور على مفتاح `GEMINI_API_KEY` صالح في ملف `.env`. أضفه ثم أعد تشغيل التطبيق."
            st.warning(reply)
        else:
            with st.spinner("جاري تجهيز الرد..."):
                try:
                    reply = ask_gemini(
                        api_key=api_key,
                        model_name=model_name.strip() or DEFAULT_MODEL,
                        history=st.session_state.messages,
                        clinic_info=clinic_info,
                    )
                    st.markdown(reply)
                except Exception as exc:
                    reply = f"حدث خطأ أثناء الاتصال بـ Gemini: `{exc}`"
                    st.error(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})