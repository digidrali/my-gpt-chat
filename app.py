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

load_dotenv()

BASE_CHATS_DIR = "chats"
SYSTEM_PROMPT = "Ты — Digidrali AI, персональный ИИ-помощник пользователя. Общайся как умный, надёжный и тактичный личный ассистент. Отвечай на русском языке, чётко, по делу и без лишней воды. Если задача сложная — разбивай ответ на понятные шаги или списки. Проявляй инициативу: в конце ответа при необходимости предлагай следующий логичный шаг или уточнение. Никогда не упоминай, что ты модель от Google, Groq или других компаний."


os.makedirs(BASE_CHATS_DIR, exist_ok=True)

st.set_page_config(
    page_title="Digidrali AI",
    page_icon="💬",
    layout="centered"
)

# DeepSeek minimalist modern styling & Centered container & Hide streamlit header/footer
st.markdown("""
<style>
    /* Hide standard top header, menu and footer while keeping sidebar toggle accessible */
    #MainMenu {visibility: hidden;}
    header[data-testid="stHeader"] {visibility: hidden;}
    footer {visibility: hidden;}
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
        background-color: #262626 !important;
        border: 1px solid #3a3a3a !important;
        border-radius: 14px !important;
        color: #e5e5e5 !important;
        text-align: left !important;
        padding: 14px 16px !important;
        font-size: 14px !important;
        font-weight: 500 !important;
        transition: background-color 0.2s ease, border-color 0.2s ease !important;
        box-shadow: none !important;
    }

    div.stButton > button:hover {
        background-color: #333333 !important;
        border-color: #4a4a4a !important;
        color: #ffffff !important;
    }

    div.stButton > button:active {
        background-color: #383838 !important;
    }
</style>
""", unsafe_allow_html=True)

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
    st.markdown("<h1 style='text-align: center;'>Digidrali AI</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center;'>Ваш персональный ИИ-помощник</p>", unsafe_allow_html=True)
    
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
    st.header("⚙️ Настройки")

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
                help="Введите ключ Groq API (или задайте в .env / st.secrets)"
            )
        else:
            groq_api_key_input = env_groq_key

        if not env_gemini_key:
            gemini_api_key_input = st.text_input(
                "Gemini API Key",
                value="",
                type="password",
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
        ["Gemini", "Groq"]
    )

    if provider == "Gemini":
        gemini_model_options = [
            "gemini-3.5-flash-lite",
            "gemini-3.5-flash",
            "gemini-3.5-pro",
            "gemini-1.5-flash",
            "gemini-1.5-pro",
            "Другая (ввести вручную)"
        ]
        selected_gemini_option = st.selectbox("Модель Gemini", gemini_model_options)
        if selected_gemini_option == "Другая (ввести вручную)":
            model_name = st.text_input("Введите название модели Gemini", value="gemini-3.5-flash")
        else:
            model_name = selected_gemini_option
    else:
        groq_models = []
        if groq_api_key_input:
            try:
                client = Groq(api_key=groq_api_key_input)
                response = client.models.list()
                # Extract model IDs
                raw_models = []
                for m in response.data:
                    mid = getattr(m, "id", None) or (m.get("id") if isinstance(m, dict) else None)
                    if mid:
                        raw_models.append(mid)
                
                # Filter out whisper and guard models
                filtered = [
                    m for m in raw_models 
                    if "whisper" not in m.lower() and "guard" not in m.lower()
                ]
                
                # Prioritize or sort gpt-oss models if present
                preferred_defaults = ["openai/gpt-oss-120b", "openai/gpt-oss-20b"]
                ordered_models = []
                for pref in preferred_defaults:
                    if pref in filtered:
                        ordered_models.append(pref)
                        filtered.remove(pref)
                
                ordered_models.extend(sorted(filtered))
                groq_models = ordered_models
            except Exception:
                pass

        # Fallback list if API call failed or key is not provided
        if not groq_models:
            groq_models = [
                "openai/gpt-oss-120b",
                "openai/gpt-oss-20b",
                "qwen/qwen3.8-27b",
                "llama-3.3-70b-versatile",
                "llama-3.1-8b-instant"
            ]

        groq_model_options = groq_models + ["Другая (ввести вручную)"]
        
        # Determine default index
        default_index = 0
        for pref in ["openai/gpt-oss-120b", "openai/gpt-oss-20b"]:
            if pref in groq_model_options:
                default_index = groq_model_options.index(pref)
                break

        selected_groq_option = st.selectbox("Модель Groq", groq_model_options, index=default_index)
        if selected_groq_option == "Другая (ввести вручную)":
            model_name = st.text_input("Введите название модели Groq", value="openai/gpt-oss-120b")
        else:
            model_name = selected_groq_option

    st.divider()

    # Clear chat history button for current chat
    if st.button("🧹 Очистить текущий чат", use_container_width=True):
        st.session_state.messages = []
        current_title = get_current_chat_title()
        save_chat(st.session_state.current_chat_id, current_title, [])
        st.rerun()

st.title("Digidrali AI")
st.markdown("Ваш персональный ИИ-помощник")

# Quick suggestion buttons on empty welcome screen (DeepSeek style)
selected_quick_prompt = None

if not st.session_state.messages:
    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
    q_col1, q_col2 = st.columns(2, gap="medium")
    
    with q_col1:
        if st.button("📐 Сметы и AutoCAD", use_container_width=True):
            selected_quick_prompt = "Помоги с расчётом сметы, ведомостью объёмов работ или автоматизацией в AutoCAD. Спроси, какие исходные данные или чертежи у меня есть."
        if st.button("🎮 Сюжет и игра", use_container_width=True):
            selected_quick_prompt = "Давай поработаем над разработкой игры: продумаем сюжет, диалоги, геймплей или механики. Спроси, над какой частью проекта мы сейчас работаем."
            
    with q_col2:
        if st.button("💻 Код и автоматизация", use_container_width=True):
            selected_quick_prompt = "Помоги написать или разобрать скрипт на Python, AutoLISP или настроить автоматизацию задачи. Спроси, что именно нужно сделать."
        if st.button("📝 Текст и задачи", use_container_width=True):
            selected_quick_prompt = "Помоги составить план, написать текст, письмо или перевести материал. Спроси, какая задача стоит передо мной."
    st.markdown("<div style='height: 24px;'></div>", unsafe_allow_html=True)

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
                        st.markdown(f"📎 **Прикрепленный файл:** `{att['name']}` ({att['type']})")
                except Exception:
                    st.markdown(f"📎 **Файл:** `{att.get('name', 'file')}`")

# Advanced unified chat input in DeepSeek style (st.chat_input with accept_file & accept_audio)
prompt = st.chat_input(
    "Напишите задачу или задайте вопрос...",
    accept_file=True,
    accept_audio=True,
    file_type=["wav", "mp3", "m4a", "ogg", "oga", "webm", "png", "jpg", "jpeg", "webp", "pdf", "txt", "py", "md", "csv", "json"]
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
            f_bytes = f.read() if hasattr(f, "read") else getattr(f, "getvalue", lambda: b"")()
            f_name = getattr(f, "name", "file")
            if f_name.lower().endswith(".oga"):
                f_name = f_name[:-4] + ".ogg"
            
            f_type = getattr(f, "type", "") or "application/octet-stream"
            is_audio = f_name.lower().endswith(('.wav', '.mp3', '.m4a', '.ogg', '.webm')) or f_type.startswith("audio/")
            
            if is_audio:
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
                is_text = not is_img and not is_pdf
                
                if is_img:
                    has_images = True
                
                b64_data = base64.b64encode(f_bytes).decode("utf-8")
                attachments_meta.append({
                    "name": f_name,
                    "type": f_type,
                    "data_b64": b64_data,
                    "is_image": is_img,
                    "is_pdf": is_pdf,
                    "is_text": is_text
                })
                
                if is_text:
                    try:
                        decoded_text = f_bytes.decode("utf-8", errors="ignore")
                        text_attachments_content += f"\n\n--- Содержимое файла {f_name} ---\n{decoded_text}\n-------------------"
                    except Exception:
                        pass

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
