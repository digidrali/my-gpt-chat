import hashlib
import hmac
import os
import json
import uuid
import base64
import re
from datetime import datetime
import streamlit as st

from dotenv import load_dotenv
from supabase import create_client, Client
from groq import Groq
from google import genai
from google.genai import types
import io
import pypdf
import openpyxl
import docx

load_dotenv()

BASE_CHATS_DIR = "chats"
SYSTEM_PROMPT = "Ты — Digidrali AI, персональный ИИ-помощник пользователя. Общайся как умный, надёжный и тактичный личный ассистент. Отвечай на русском языке, чётко, по делу и без лишней воды. Если задача сложная — разбивай ответ на понятные шаги или списки. Проявляй инициативу: в конце ответа при необходимости предлагай следующий логичный шаг или уточнение. Никогда не упоминай, что ты модель от Google, Groq или других компаний."

os.makedirs(BASE_CHATS_DIR, exist_ok=True)

# 1. Убедимся, что st.set_page_config стоит самой первой командой Streamlit (до любых markdown, session_state и т.д.)
st.set_page_config(
    page_title="Digidrali AI",
    page_icon="💬",
    layout="centered",
    initial_sidebar_state="expanded"
)

# JavaScript snippet to clear "· Streamlit" from browser tab title
st.components.v1.html("""
<script>
    function clearStreamlitSuffix() {
        if (parent && parent.document && parent.document.title) {
            if (parent.document.title.includes("· Streamlit")) {
                parent.document.title = "Digidrali AI";
            }
        }
    }
    clearStreamlitSuffix();
    setInterval(clearStreamlitSuffix, 300);
    const observer = new MutationObserver(clearStreamlitSuffix);
    if (parent && parent.document) {
        observer.observe(parent.document.querySelector('head > title') || parent.document.head, {subtrees: true, childList: true, characterData: true});
    }
</script>
""", height=0)

# DeepSeek minimalist modern styling & Centered container & Hide streamlit header/footer/decoration
st.markdown("""
<style>
    [data-testid="stToolbar"], [data-testid="stDecoration"], #MainMenu, footer {
        display: none !important;
    }
    [data-testid="manage-app-button"], .stAppDeployButton, viewer-badge {
        display: none !important;
    }

    /* Main container and layout */
    .stMainBlockContainer {
        max-width: 800px;
        margin: 0 auto;
        padding-bottom: 120px;
    }
    
    /* Global font and background styling */
    body {
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    }

    /* Compact sidebar styling */
    [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
        gap: 0.4rem !important;
    }
    [data-testid="stSidebar"] hr {
        margin: 0.75rem 0 !important;
    }
    [data-testid="stSidebar"] h2 {
        font-size: 1rem !important;
        margin-bottom: 0.2rem !important;
        padding-top: 0.2rem !important;
    }

    /* Welcome screen container */
    .digidrali-welcome {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        margin-top: 8vh;
        text-align: center;
    }
    .digidrali-title {
        font-size: 2.5rem;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 0.5rem;
        letter-spacing: -0.02em;
    }
    .digidrali-subtitle {
        font-size: 1.15rem;
        color: #a0a0a0;
        margin-bottom: 2rem;
    }
    .digidrali-suggestions {
        max-width: 680px;
        margin: 0 auto;
        width: 100%;
    }

    /* Chat message styling */
    .stChatMessage {
        border-radius: 16px;
        padding: 1rem;
        margin-bottom: 1rem;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
        border: 1px solid rgba(0, 0, 0, 0.06);
    }
    
    /* DeepSeek capsule chat input styling in dark theme */
    div.stChatInput {
        position: fixed;
        bottom: 24px;
        left: 50%;
        transform: translateX(-50%);
        width: 100%;
        max-width: 760px;
        padding: 0 16px;
        z-index: 999999;
    }

    /* Bottom wrapper / container background alignment */
    [data-testid="stBottom"], [data-testid="stBottomBlockContainer"] {
        background-color: transparent !important;
    }

    div.stChatInput > div {
        border-radius: 28px !important;
        border: 1px solid #424242 !important;
        background-color: #2f2f2f !important;
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.4) !important;
        padding: 4px 12px !important;
    }

    div.stChatInput textarea {
        border-radius: 24px !important;
        background-color: transparent !important;
        color: #ececec !important;
        border: none !important;
        box-shadow: none !important;
        padding-top: 10px !important;
        padding-bottom: 10px !important;
    }

    div.stChatInput textarea::placeholder {
        color: #9e9e9e !important;
        opacity: 1 !important;
    }

    div.stChatInput textarea:focus {
        border: none !important;
        box-shadow: none !important;
        color: #ececec !important;
    }

    /* Icons inside st.chat_input (attach file, microphone, send, etc.) */
    div.stChatInput button, 
    div.stChatInput [data-testid="stChatInputButton"],
    div.stChatInput svg {
        color: #d4d4d4 !important;
        fill: #d4d4d4 !important;
    }

    div.stChatInput button:hover,
    div.stChatInput [data-testid="stChatInputButton"]:hover {
        color: #ffffff !important;
        background-color: rgba(255, 255, 255, 0.08) !important;
        border-radius: 50% !important;
    }

    /* Hide standard file uploader since chat_input now handles files/audio */
    .uploaded-file-section {
        display: none;
    }

    /* DeepSeek Quick Suggestion Buttons */
    div.stButton > button {
        background-color: #212121 !important;
        border: 1px solid #383838 !important;
        border-radius: 12px !important;
        color: #e5e5e5 !important;
        text-align: left !important;
        padding: 12px 16px !important;
        font-size: 14px !important;
        font-weight: 500 !important;
        min-height: 54px !important;
        transition: all 0.2s ease !important;
        box-shadow: none !important;
    }

    div.stButton > button:hover {
        background-color: #2a2a2a !important;
        border-color: #555555 !important;
        color: #ffffff !important;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2) !important;
    }

    div.stButton > button:active {
        background-color: #383838 !important;
    }
</style>
""", unsafe_allow_html=True)

# Document extraction helper function (Task 3)
def extract_document_text(uploaded_file, max_chars: int = 30000) -> str:
    """
    Extracts text from various file formats (txt, csv, py, lsp, json, md, pdf, xlsx, xls, docx).
    Applies robust decoding for text files and character limits (e.g. 30,000 chars).
    """
    filename = getattr(uploaded_file, "name", "file").lower()
    file_bytes = uploaded_file.read() if hasattr(uploaded_file, "read") else getattr(uploaded_file, "getvalue", lambda: b"")()
    
    extracted_text = ""

    try:
        # 1. Text & code scripts
        if filename.endswith(('.txt', '.csv', '.py', '.lsp', '.json', '.md')):
            try:
                extracted_text = file_bytes.decode("utf-8")
            except UnicodeDecodeError:
                try:
                    extracted_text = file_bytes.decode("cp1251")
                except Exception:
                    extracted_text = file_bytes.decode("utf-8", errors="replace")

        # 2. PDF documents via pypdf
        elif filename.endswith('.pdf'):
            reader = pypdf.PdfReader(io.BytesIO(file_bytes))
            pages_text = []
            for i, page in enumerate(reader.pages):
                txt = page.extract_text()
                if txt:
                    pages_text.append(f"--- Страница {i+1} ---\n{txt}")
            extracted_text = "\n\n".join(pages_text)

        # 3. Excel tables via openpyxl
        elif filename.endswith(('.xlsx', '.xls')):
            wb = openpyxl.load_workbook(io.BytesIO(file_bytes), data_only=True)
            sheet_texts = []
            for sheet_name in wb.sheetnames:
                sheet = wb[sheet_name]
                rows_data = []
                for row in sheet.iter_rows(values_only=True):
                    row_str = " | ".join([str(cell) if cell is not None else "" for cell in row])
                    if row_str.strip():
                        rows_data.append(row_str)
                if rows_data:
                    sheet_texts.append(f"--- Лист: {sheet_name} ---\n" + "\n".join(rows_data))
            extracted_text = "\n\n".join(sheet_texts)

        # 4. Word documents via python-docx
        elif filename.endswith('.docx'):
            doc = docx.Document(io.BytesIO(file_bytes))
            doc_parts = []
            for p in doc.paragraphs:
                if p.text.strip():
                    doc_parts.append(p.text)
            for table in doc.tables:
                for row in table.rows:
                    row_str = " | ".join([cell.text.strip() for cell in row.cells])
                    if row_str.strip():
                        doc_parts.append(row_str)
            extracted_text = "\n".join(doc_parts)

        else:
            # Fallback for generic text/binary files
            try:
                extracted_text = file_bytes.decode("utf-8", errors="replace")
            except Exception:
                extracted_text = f"[Бинарный файл или неподдерживаемый формат: {filename}]"

    except Exception as e:
        extracted_text = f"[Ошибка при извлечении текста из файла {filename}: {e}]"

    # Limit total extracted text characters to prevent context overflow (default 30,000 chars)
    if len(extracted_text) > max_chars:
        extracted_text = extracted_text[:max_chars] + f"\n\n[Текст файла обрезен, так как превысил лимит в {max_chars} символов]"

    return extracted_text




# Supabase Initialization
SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")
if not SUPABASE_URL:
    try:
        SUPABASE_URL = st.secrets.get("SUPABASE_URL", "")
    except Exception:
        pass
if not SUPABASE_KEY:
    try:
        SUPABASE_KEY = st.secrets.get("SUPABASE_KEY", "")
    except Exception:
        pass

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY) if SUPABASE_URL and SUPABASE_KEY else None

# Token helper functions (Requirement 2)
def create_auth_token(username: str) -> str:
    signature = hmac.new(SUPABASE_KEY.encode(), username.encode(), hashlib.sha256).hexdigest()[:16]
    return f"{username}:{signature}"

def verify_auth_token(token: str) -> str | None:
    if not token or ":" not in token:
        return None
    try:
        username, signature = token.split(":", 1)
        expected_signature = hmac.new(SUPABASE_KEY.encode(), username.encode(), hashlib.sha256).hexdigest()[:16]
        if hmac.compare_digest(signature, expected_signature):
            if supabase:
                resp = supabase.table("users").select("*").eq("username", username).execute()
                if resp.data:
                    return username
    except Exception:
        pass
    return None

# Token-based session auto-restoration on page load (Requirement 3)
if "user" not in st.session_state or not st.session_state["user"]:
    token = st.query_params.get("token")
    if token:
        verified_user = verify_auth_token(token)
        if verified_user:
            st.session_state["user"] = verified_user

# Authentication check (Requirement 1)
if "user" not in st.session_state or not st.session_state["user"]:
    st.markdown("""
        <div class="digidrali-welcome" style="margin-top: 12vh;">
            <div class="digidrali-title">Digidrali AI</div>
            <div class="digidrali-subtitle">Ваш персональный ИИ-помощник</div>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        tab_login, tab_register = st.tabs(["Вход", "Регистрация"])
        
        with tab_login:
            st.subheader("Вход в систему")
            login_user = st.text_input("Логин", key="login_username")
            login_pass = st.text_input("Пароль", type="password", key="login_password")
            if st.button("Войти", use_container_width=True):
                if not login_user or not login_pass:
                    st.error("Заполните все поля")
                elif not supabase:
                    st.error("Не настроено подключение к Supabase (SUPABASE_URL / SUPABASE_KEY)")
                else:
                    try:
                        resp = supabase.table("users").select("*").eq("username", login_user).execute()
                        users_found = resp.data
                        if not users_found:
                            st.error("Пользователь с таким логином не найден")
                        else:
                            user_record = users_found[0]
                            expected_hash = user_record.get("password_hash")
                            entered_hash = hashlib.sha256(login_pass.encode()).hexdigest()
                            if entered_hash == expected_hash:
                                st.session_state["user"] = login_user
                                st.query_params["token"] = create_auth_token(login_user)
                                st.success("Успешный вход!")
                                st.rerun()
                            else:
                                st.error("Неверный пароль")
                    except Exception as e:
                        st.error(f"Ошибка при авторизации: {e}")

        with tab_register:
            st.subheader("Регистрация аккаунта")
            reg_user = st.text_input("Логин", key="reg_username")
            reg_pass = st.text_input("Пароль", type="password", key="reg_password")
            reg_pass_confirm = st.text_input("Подтвердите пароль", type="password", key="reg_password_confirm")
            if st.button("Зарегистрироваться", use_container_width=True):
                if not reg_user or not reg_pass:
                    st.error("Заполните все поля")
                elif reg_pass != reg_pass_confirm:
                    st.error("Пароли не совпадают")
                elif not supabase:
                    st.error("Не настроено подключение к Supabase (SUPABASE_URL / SUPABASE_KEY)")
                else:
                    try:
                        resp = supabase.table("users").select("*").eq("username", reg_user).execute()
                        if resp.data:
                            st.error("Логин уже занят")
                        else:
                            pw_hash = hashlib.sha256(reg_pass.encode()).hexdigest()
                            supabase.table("users").insert({"username": reg_user, "password_hash": pw_hash}).execute()
                            st.session_state["user"] = reg_user
                            st.query_params["token"] = create_auth_token(reg_user)
                            st.success("Регистрация успешна! Вход выполнен.")
                            st.rerun()
                    except Exception as e:
                        st.error(f"Ошибка при регистрации: {e}")

    st.stop()


def sanitize_username(raw_id: str) -> str:
    cleaned = re.sub(r'[^a-zA-Z0-9\-_]', '', raw_id)
    return cleaned if cleaned else "default"

def get_user_chats_dir() -> str:
    current_user = st.session_state.get("user", "default")
    safe_user = sanitize_username(current_user)
    user_dir = os.path.join(BASE_CHATS_DIR, safe_user)
    os.makedirs(user_dir, exist_ok=True)
    return user_dir

def get_chats_list():
    chats = []
    user_dir = get_user_chats_dir()
    if os.path.exists(user_dir):
        for filename in os.listdir(user_dir):
            if filename.endswith(".json"):
                path = os.path.join(user_dir, filename)
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        chats.append({
                            "id": data.get("id", filename[:-5]),
                            "title": data.get("title", "Новый чат"),
                            "created_at": data.get("created_at", datetime.now().isoformat()),
                            "messages": data.get("messages", [])
                        })
                except Exception:
                    pass
    chats.sort(key=lambda x: x["created_at"], reverse=True)
    return chats

def save_chat(chat_id, title, messages):
    user_dir = get_user_chats_dir()
    path = os.path.join(user_dir, f"{chat_id}.json")
    created_at = datetime.now().isoformat()
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                old_data = json.load(f)
                created_at = old_data.get("created_at", created_at)
        except Exception:
            pass

    data = {
        "id": chat_id,
        "title": title,
        "created_at": created_at,
        "messages": messages
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def delete_chat_file(chat_id):
    user_dir = get_user_chats_dir()
    path = os.path.join(user_dir, f"{chat_id}.json")
    if os.path.exists(path):
        os.remove(path)

def get_current_chat_title():
    user_dir = get_user_chats_dir()
    path = os.path.join(user_dir, f"{st.session_state.current_chat_id}.json")
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f).get("title", "Новый чат")
        except Exception:
            pass
    return "Новый чат"

if "current_chat_id" not in st.session_state:
    chats = get_chats_list()
    if chats:
        st.session_state.current_chat_id = chats[0]["id"]
        st.session_state.messages = chats[0]["messages"]
    else:
        new_id = str(uuid.uuid4())
        st.session_state.current_chat_id = new_id
        st.session_state.messages = []
        save_chat(new_id, "Новый чат", [])

if "messages" not in st.session_state:
    user_dir = get_user_chats_dir()
    path = os.path.join(user_dir, f"{st.session_state.current_chat_id}.json")
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                st.session_state.messages = data.get("messages", [])
        except Exception:
            st.session_state.messages = []
    else:
        st.session_state.messages = []




# Sidebar Configuration
with st.sidebar:
    # 4. Profile block: display current login and Logout button (Requirement 5)
    st.header("👤 Профиль")
    st.markdown(f"**Логин:** `{st.session_state.get('user', '')}`")
    if st.button("🚪 Выйти", use_container_width=True):
        st.session_state["user"] = None
        st.query_params.clear()
        if "current_chat_id" in st.session_state:
            del st.session_state["current_chat_id"]
        if "messages" in st.session_state:
            del st.session_state["messages"]
        st.rerun()

    st.markdown("---")
    st.header("📂 Мои чаты")

    if st.button("➕ Новый чат", use_container_width=True):
        new_id = str(uuid.uuid4())
        st.session_state.current_chat_id = new_id
        st.session_state.messages = []
        save_chat(new_id, "Новый чат", [])
        st.rerun()

    st.markdown("---")

    # Display list of chats
    chats_list = get_chats_list()
    for chat in chats_list:
        c_id = chat["id"]
        c_title = chat["title"]
        is_active = (c_id == st.session_state.current_chat_id)
        
        col1, col2 = st.columns([0.8, 0.2])
        with col1:
            btn_label = f"▶ {c_title}" if is_active else c_title
            if st.button(btn_label, key=f"chat_btn_{c_id}", use_container_width=True):
                st.session_state.current_chat_id = c_id
                st.session_state.messages = chat["messages"]
                st.rerun()
        with col2:
            if st.button("🗑️", key=f"del_btn_{c_id}", help="Удалить чат"):
                delete_chat_file(c_id)
                if st.session_state.current_chat_id == c_id:
                    remaining_chats = get_chats_list()
                    if remaining_chats:
                        st.session_state.current_chat_id = remaining_chats[0]["id"]
                        st.session_state.messages = remaining_chats[0]["messages"]
                    else:
                        new_id = str(uuid.uuid4())
                        st.session_state.current_chat_id = new_id
                        st.session_state.messages = []
                        save_chat(new_id, "Новый чат", [])
                st.rerun()

    st.markdown("---")
    
    # 1. Compact Settings Expander (Task 1)
    with st.expander("⚙️ Настройки модели", expanded=False):
        # API Keys input (fallback to environment variables and Streamlit secrets)
        env_groq_key = os.getenv("GROQ_API_KEY", "")
        if not env_groq_key:
            try:
                env_groq_key = st.secrets.get("GROQ_API_KEY", "") or st.secrets["GROQ_API_KEY"]
            except Exception:
                pass

        env_gemini_key = os.getenv("GEMINI_API_KEY", "")
        if not env_gemini_key:
            try:
                env_gemini_key = st.secrets.get("GEMINI_API_KEY", "") or st.secrets["GEMINI_API_KEY"]
            except Exception:
                pass

        # Conditionally show API key input fields only if they are not already loaded from environment/secrets
        has_missing_keys = not env_groq_key or not env_gemini_key
        if has_missing_keys:
            st.subheader("🔑 API Ключи")
            if not env_groq_key:
                groq_api_key_input = st.text_input(
                    "Groq API Key",
                    value="",
                    type="password",
                    key="sidebar_groq_key",
                    help="Введите ключ Groq API (или задайте в .env / st.secrets)"
                )
            else:
                groq_api_key_input = env_groq_key

            if not env_gemini_key:
                gemini_api_key_input = st.text_input(
                    "Gemini API Key",
                    value="",
                    type="password",
                    key="sidebar_gemini_key",
                    help="Введите ключ Google Gemini API (или задайте в .env / st.secrets)"
                )
            else:
                gemini_api_key_input = env_gemini_key
            st.divider()
        else:
            groq_api_key_input = env_groq_key
            gemini_api_key_input = env_gemini_key

        # Provider and Model selection
        provider = st.selectbox(
            "Провайдер ИИ",
            ["Gemini", "Groq"],
            key="sidebar_ai_provider"
        )

        if provider == "Gemini":
            gemini_model_options = [
                "gemini-3.5-flash-lite",
                "gemini-3.5-flash",
                "gemini-3.5-pro",
                "gemini-2.5-flash",
                "gemini-2.5-pro",
                "gemini-1.5-flash",
                "gemini-1.5-pro",
                "Другая (ввести вручную)"
            ]
            selected_gemini_option = st.selectbox("Модель Gemini", gemini_model_options, key="sidebar_gemini_model")
            if selected_gemini_option == "Другая (ввести вручную)":
                model_name = st.text_input("Введите название модели Gemini", value="gemini-3.5-flash-lite", key="sidebar_gemini_custom")
            else:
                model_name = selected_gemini_option
        else:
            groq_models = []
            if groq_api_key_input:
                try:
                    client = Groq(api_key=groq_api_key_input)
                    response = client.models.list()
                    raw_models = []
                    for m in response.data:
                        mid = getattr(m, "id", None) or (m.get("id") if isinstance(m, dict) else None)
                        if mid:
                            raw_models.append(mid)
                    
                    filtered = [
                        m for m in raw_models 
                        if "whisper" not in m.lower() and "guard" not in m.lower()
                    ]
                    
                    preferred_defaults = ["meta-llama/llama-4-scout-17b-16e-instruct", "openai/gpt-oss-120b", "openai/gpt-oss-20b", "llama-3.3-70b-versatile"]
                    ordered_models = []
                    for pref in preferred_defaults:
                        if pref in filtered:
                            ordered_models.append(pref)
                            filtered.remove(pref)
                    
                    ordered_models.extend(sorted(filtered))
                    groq_models = ordered_models
                except Exception:
                    pass

            if not groq_models:
                groq_models = [
                    "meta-llama/llama-4-scout-17b-16e-instruct",
                    "openai/gpt-oss-120b",
                    "openai/gpt-oss-20b",
                    "llama-3.3-70b-versatile",
                    "llama-3.1-8b-instant"
                ]

            groq_model_options = groq_models + ["Другая (ввести вручную)"]
            
            default_index = 0
            for pref in ["meta-llama/llama-4-scout-17b-16e-instruct", "openai/gpt-oss-120b"]:
                if pref in groq_model_options:
                    default_index = groq_model_options.index(pref)
                    break

            selected_groq_option = st.selectbox("Модель Groq", groq_model_options, index=default_index, key="sidebar_groq_model")
            if selected_groq_option == "Другая (ввести вручную)":
                model_name = st.text_input("Введите название модели Groq", value="meta-llama/llama-4-scout-17b-16e-instruct", key="sidebar_groq_custom")
            else:
                model_name = selected_groq_option

    st.markdown("---")

    # Clear chat history button for current chat
    if st.button("🧹 Очистить текущий чат", use_container_width=True):
        st.session_state.messages = []
        current_title = get_current_chat_title()
        save_chat(st.session_state.current_chat_id, current_title, [])
        st.rerun()


# ==========================================
# Task 2: Compact top control panel in main workspace
# ==========================================
top_col1, top_col2, top_col3 = st.columns([1, 1, 6])

with top_col1:
    with st.popover("⚙️ Настройки модели", use_container_width=True):
        st.subheader("Настройки ИИ")
        pop_provider = st.selectbox(
            "Провайдер ИИ",
            ["Gemini", "Groq"],
            key="popover_ai_provider",
            index=0 if st.session_state.get("sidebar_ai_provider", "Gemini") == "Gemini" else 1
        )
        st.session_state["sidebar_ai_provider"] = pop_provider
        
        env_groq_key = os.getenv("GROQ_API_KEY", "")
        if not env_groq_key:
            try:
                env_groq_key = st.secrets.get("GROQ_API_KEY", "")
            except Exception:
                pass
        env_gemini_key = os.getenv("GEMINI_API_KEY", "")
        if not env_gemini_key:
            try:
                env_gemini_key = st.secrets.get("GEMINI_API_KEY", "")
            except Exception:
                pass

        if not env_groq_key:
            pop_groq_key = st.text_input("Groq API Key", value=st.session_state.get("sidebar_groq_key", ""), type="password", key="popover_groq_key")
            st.session_state["sidebar_groq_key"] = pop_groq_key
        if not env_gemini_key:
            pop_gemini_key = st.text_input("Gemini API Key", value=st.session_state.get("sidebar_gemini_key", ""), type="password", key="popover_gemini_key")
            st.session_state["sidebar_gemini_key"] = pop_gemini_key

        if pop_provider == "Gemini":
            pop_model = st.selectbox("Модель Gemini", ["gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-3.5-pro", "gemini-2.5-flash", "gemini-1.5-flash", "gemini-1.5-pro"], key="popover_gemini_model")
            st.session_state["sidebar_gemini_model"] = pop_model
        else:
            pop_model = st.selectbox("Модель Groq", ["meta-llama/llama-4-scout-17b-16e-instruct", "openai/gpt-oss-120b", "llama-3.3-70b-versatile", "llama-3.1-8b-instant"], key="popover_groq_model")
            st.session_state["sidebar_groq_model"] = pop_model

with top_col2:
    if st.button("☰ Чаты", use_container_width=True):
        pass

# JS script to find and click the sidebar expansion button in parent.document when "☰ Чаты" is clicked
st.components.v1.html("""
<script>
    function toggleSidebar() {
        const doc = parent.document;
        const selectors = [
            '[data-testid="stExpandSidebarButton"]',
            '[data-testid="collapsedControl"]',
            'button[kind="header"]',
            'header button',
            '[data-testid="stHeader"] button'
        ];
        
        let clicked = false;
        for (const selector of selectors) {
            const el = doc.querySelector(selector);
            if (el) {
                if (el.tagName === 'BUTTON') {
                    el.click();
                    clicked = true;
                    break;
                } else {
                    const btn = el.querySelector('button');
                    if (btn) {
                        btn.click();
                        clicked = true;
                        break;
                    }
                }
            }
        }
        
        if (!clicked) {
            const headerButtons = doc.querySelectorAll('header button, [data-testid="stHeader"] button');
            if (headerButtons.length > 0) {
                headerButtons[0].click();
            }
        }
    }
    toggleSidebar();
</script>
""", height=0)

selected_quick_prompt = None

if not st.session_state.messages:
    st.markdown("""
        <div class="digidrali-welcome">
            <div class="digidrali-title">Digidrali AI</div>
            <div class="digidrali-subtitle">Ваш персональный ИИ-помощник</div>
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<div class='digidrali-suggestions'>", unsafe_allow_html=True)
    q_col1, q_col2 = st.columns(2, gap="medium")
    
    with q_col1:
        if st.button("📐 Сметы и AutoCAD", use_container_width=True):
            selected_quick_prompt = "Помоги с расчётом сметы, ведомостью объёмов работ или автоматизацией в AutoCAD. Спроси, какие исходные данные или чертежи у меня есть."
            st.rerun()
        if st.button("🎮 Сюжет и игра", use_container_width=True):
            selected_quick_prompt = "Давай поработаем над разработкой игры: продумаем сюжет, диалоги, геймплей или механики. Спроси, над какой частью проекта мы сейчас работаем."
            st.rerun()
            
    with q_col2:
        if st.button("💻 Код и автоматизация", use_container_width=True):
            selected_quick_prompt = "Помоги написать или разобрать скрипт на Python, AutoLISP или настроить автоматизацию задачи. Спроси, что именно нужно сделать."
            st.rerun()
        if st.button("📝 Текст и задачи", use_container_width=True):
            selected_quick_prompt = "Помоги составить план, написать текст, письмо или перевести материал. Спроси, какая задача стоит перед мной."
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("<div style='height: 24px;'></div>", unsafe_allow_html=True)
else:
    pass

# Display existing chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if message.get("content"):
            st.markdown(message["content"])
        
        # Render attachments if any
        if message.get("attachments"):
            for att in message["attachments"]:
                try:
                    file_bytes = base64.b64decode(att["data_b64"])
                    if att.get("is_image"):
                        st.image(file_bytes, caption=att["name"], width=350)
                    else:
                        st.markdown(f"📄 **{att['name']}**")
                except Exception:
                    st.markdown(f"📄 **{att.get('name', 'file')}**")

# Advanced unified chat input in DeepSeek style (st.chat_input with accept_file & accept_audio)
prompt = st.chat_input(
    "Напишите задачу или задайте вопрос...",
    accept_file=True,
    accept_audio=True,
    file_type=["png", "jpg", "jpeg", "webp", "wav", "mp3", "m4a", "ogg", "oga", "webm", "pdf", "xlsx", "xls", "docx", "txt", "csv", "py", "lsp", "json", "md"]
)

if selected_quick_prompt:
    prompt = selected_quick_prompt

if prompt is not None:
    p_text = getattr(prompt, "text", None) if not isinstance(prompt, dict) else prompt.get("text", "")
    p_audio = getattr(prompt, "audio", None) if not isinstance(prompt, dict) else prompt.get("audio", None)
    p_files = getattr(prompt, "files", None) if not isinstance(prompt, dict) else prompt.get("files", [])
    
    if isinstance(prompt, str):
        p_text = prompt
        p_audio = None
        p_files = []

    transcribed_audio_text = ""
    
    if p_audio is not None:
        try:
            if groq_api_key_input:
                client = Groq(api_key=groq_api_key_input)
                audio_bytes = p_audio.read() if hasattr(p_audio, "read") else p_audio
                import tempfile
                with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_audio:
                    tmp_audio.write(audio_bytes)
                    tmp_audio_path = tmp_audio.name
                
                with open(tmp_audio_path, "rb") as audio_file:
                    transcript = client.audio.transcriptions.create(
                        model="whisper-large-v3-turbo",
                        file=audio_file
                    )
                    transcribed_audio_text = getattr(transcript, "text", "") or (transcript.get("text", "") if isinstance(transcript, dict) else "")
                
                try:
                    os.unlink(tmp_audio_path)
                except Exception:
                    pass
            else:
                st.warning("⚠️ Обнаружена аудиозапись, но не указан GROQ_API_KEY для распознавания речи через Whisper.")
        except Exception as e:
            st.error(f"Ошибка при распознавании аудио через Groq Whisper: {e}")

    attachments_meta = []
    text_attachments_content = ""
    has_images = False

    if p_files:
        for f in p_files:
            f_name = getattr(f, "name", "file")
            if f_name.lower().endswith(".oga"):
                f_name = f_name[:-4] + ".ogg"
            
            f_type = getattr(f, "type", "") or "application/octet-stream"
            is_audio = f_name.lower().endswith(('.wav', '.mp3', '.m4a', '.ogg', '.webm')) or f_type.startswith("audio/")
            
            if is_audio:
                f_bytes = f.read() if hasattr(f, "read") else getattr(f, "getvalue", lambda: b"")()
                try:
                    if groq_api_key_input:
                        client = Groq(api_key=groq_api_key_input)
                        import tempfile
                        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(f_name)[1] or ".wav") as tmp_audio:
                            tmp_audio.write(f_bytes)
                            tmp_audio_path = tmp_audio.name
                        
                        with open(tmp_audio_path, "rb") as audio_file:
                            transcript = client.audio.transcriptions.create(
                                model="whisper-large-v3-turbo",
                                file=audio_file
                            )
                            t_text = getattr(transcript, "text", "") or (transcript.get("text", "") if isinstance(transcript, dict) else "")
                            if t_text:
                                transcribed_audio_text += f"\n{t_text}"
                        try:
                            os.unlink(tmp_audio_path)
                        except Exception:
                            pass
                except Exception as e:
                    st.error(f"Ошибка при транскрипции прикрепленного аудиофайла {f_name}: {e}")
            else:
                is_img = f_type.startswith("image/") or f_name.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))
                is_pdf = f_type == "application/pdf" or f_name.lower().endswith('.pdf')
                
                if is_img:
                    has_images = True
                    f_bytes = f.read() if hasattr(f, "read") else getattr(f, "getvalue", lambda: b"")()
                    b64_data = base64.b64encode(f_bytes).decode("utf-8")
                    attachments_meta.append({
                        "name": f_name,
                        "type": f_type,
                        "data_b64": b64_data,
                        "is_image": True,
                        "is_pdf": False,
                        "is_text": False
                    })
                else:
                    # Document or code or script file -> use extract_document_text
                    doc_text = extract_document_text(f)
                    # For saving attachments meta without binary data (Requirement 4)
                    attachments_meta.append({
                        "name": f_name,
                        "type": f_type,
                        "data_b64": "",  # No binary data stored in history as requested
                        "is_image": False,
                        "is_pdf": is_pdf,
                        "is_text": True
                    })
                    if doc_text:
                        text_attachments_content += f"\n\n--- Содержимое документа / файла {f_name} ---\n{doc_text}\n--------------------------------------------"

    if provider == "Groq" and has_images:
        st.warning("⚠️ Вы прикрепили изображение, но выбран провайдер Groq. Для анализа изображений рекомендуется переключиться на провайдер Gemini в боковой панели.")

    effective_prompt = p_text if p_text else ""
    if transcribed_audio_text:
        if effective_prompt:
            effective_prompt += f"\n{transcribed_audio_text.strip()}"
        else:
            effective_prompt = transcribed_audio_text.strip()

    if text_attachments_content:
        if effective_prompt:
            effective_prompt += f"\n{text_attachments_content}"
        else:
            effective_prompt = f"Пожалуйста, проанализируй прикрепленные файлы:{text_attachments_content}"

    if not effective_prompt and has_images:
        effective_prompt = "Проанализируй это изображение и опиши, что на нём, или помоги решить задачу с картинки."

    if not effective_prompt and not attachments_meta:
        st.stop()

    user_message_record = {
        "role": "user",
        "content": effective_prompt,
        "attachments": attachments_meta
    }
    st.session_state.messages.append(user_message_record)
    
    current_title = get_current_chat_title()
    title_source = effective_prompt if effective_prompt else (attachments_meta[0]["name"] if attachments_meta else "Новый чат")
    if current_title == "Новый чат" and len(st.session_state.messages) == 1:
        current_title = title_source[:30].strip()
        if not current_title:
            current_title = "Новый чат"

    save_chat(st.session_state.current_chat_id, current_title, st.session_state.messages)

    with st.chat_message("user"):
        if effective_prompt:
            st.markdown(effective_prompt)
        for att in attachments_meta:
            try:
                file_bytes = base64.b64decode(att["data_b64"])
                if att.get("is_image"):
                    st.image(file_bytes, caption=att["name"], width=350)
                else:
                    st.markdown(f"📎 **Прикрепленный файл:** `{att['name']}` ({att['type']})")
            except Exception:
                pass

    # Generate assistant response
    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        full_response = ""

        if provider == "Groq":
            if not groq_api_key_input:
                st.error("Пожалуйста, укажите Groq API Key в боковой панели или в файле .env")
            else:
                try:
                    client = Groq(api_key=groq_api_key_input)
                    
                    # Construct messages including system prompt
                    messages_payload = []
                    if SYSTEM_PROMPT:
                        messages_payload.append({"role": "system", "content": SYSTEM_PROMPT})
                    
                    for m in st.session_state.messages:
                        messages_payload.append({"role": m["role"], "content": m["content"]})

                    stream = client.chat.completions.create(
                        model=model_name,
                        messages=messages_payload,
                        stream=True
                    )

                    for chunk in stream:
                        content = chunk.choices[0].delta.content
                        if content:
                            full_response += content
                            response_placeholder.markdown(full_response + "▌")
                    response_placeholder.markdown(full_response)
                except Exception as e:
                    st.error(f"Ошибка при работе с Groq: {e}")

        elif provider == "Gemini":
            if not gemini_api_key_input:
                st.error("Пожалуйста, укажите Gemini API Key в боковой панели или в файле .env")
            else:
                try:
                    # Initialize client using new google-genai SDK
                    client = genai.Client(api_key=gemini_api_key_input)

                    # Build contents / history for Gemini
                    contents = []
                    for m in st.session_state.messages:
                        role = "user" if m["role"] == "user" else "model"
                        parts = []
                        
                        if m.get("content"):
                            parts.append(types.Part.from_text(text=m["content"]))
                            
                        if m.get("attachments") and role == "user":
                            for att in m["attachments"]:
                                try:
                                    raw_bytes = base64.b64decode(att["data_b64"])
                                    mime = att["type"]
                                    if att.get("is_image") or att.get("is_pdf"):
                                        parts.append(types.Part.from_bytes(data=raw_bytes, mime_type=mime))
                                    elif att.get("is_text"):
                                        text_str = raw_bytes.decode("utf-8", errors="ignore")
                                        parts.append(types.Part.from_text(text=f"\n[Файл: {att['name']}]\n{text_str}"))
                                except Exception:
                                    pass

                        contents.append(
                            types.Content(
                                role=role,
                                parts=parts if parts else [types.Part.from_text(text="[Пусто]")]
                            )
                        )

                    config = types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT)

                    response_stream = client.models.generate_content_stream(
                        model=model_name,
                        contents=contents,
                        config=config
                    )

                    for chunk in response_stream:
                        if chunk.text:
                            full_response += chunk.text
                            response_placeholder.markdown(full_response + "▌")
                    response_placeholder.markdown(full_response)
                except Exception as e:
                    st.error(f"Ошибка при работе с Gemini: {e}")

        if full_response:
            st.session_state.messages.append({"role": "assistant", "content": full_response})
            save_chat(st.session_state.current_chat_id, current_title, st.session_state.messages)
