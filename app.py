"""
Главный модуль приложения Digidrali AI (app.py)
----------------------------------------------
Точка входа Streamlit. Интегрирует модули стилей, базы данных/авторизации,
обработки файлов/аудио и ИИ-клиента.
"""

import os
import uuid
import base64
import io
import streamlit as st
from dotenv import load_dotenv

import styles
import auth_db
import file_utils
import ai_client

load_dotenv()

st.set_page_config(
    page_title="Digidrali AI",
    page_icon="💬",
    layout="centered",
    initial_sidebar_state="expanded"
)

styles.apply_custom_styles()

if "user" not in st.session_state or not st.session_state["user"]:
    token = st.query_params.get("token")
    if token:
        verified_user = auth_db.verify_auth_token(token)
        if verified_user:
            st.session_state["user"] = verified_user

if "user" not in st.session_state or not st.session_state["user"]:
    auth_db.render_auth_screen()
    st.stop()

if "current_chat_id" not in st.session_state:
    chats = auth_db.get_chats_list()
    if chats:
        st.session_state.current_chat_id = chats[0]["id"]
        st.session_state.messages = chats[0]["messages"]
    else:
        new_id = str(uuid.uuid4())
        st.session_state.current_chat_id = new_id
        st.session_state.messages = []
        auth_db.save_chat(new_id, "Новый чат", [])

if "messages" not in st.session_state:
    user_dir = auth_db.get_user_chats_dir()
    path = os.path.join(user_dir, f"{st.session_state.current_chat_id}.json")
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                st.session_state.messages = __import__('json').load(f).get("messages", [])
        except Exception:
            st.session_state.messages = []
    else:
        st.session_state.messages = []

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

groq_api_key_input = env_groq_key if env_groq_key else st.session_state.get("groq_key", "")
gemini_api_key_input = env_gemini_key if env_gemini_key else st.session_state.get("gemini_key", "")

ai_provider = st.session_state.get("ai_provider", "Gemini")
provider = ai_provider
if ai_provider == "Gemini":
    model_name = st.session_state.get("gemini_model", "gemini-3.5-flash-lite")
else:
    model_name = st.session_state.get("groq_model", "meta-llama/llama-4-scout-17b-16e-instruct")

with st.sidebar:
    with st.expander("⚙️ Настройки модели", expanded=False):
        st.subheader("Настройки ИИ")
        pop_provider = st.selectbox(
            "Провайдер ИИ",
            ["Gemini", "Groq"],
            key="ai_provider",
            index=0 if st.session_state.get("ai_provider", "Gemini") == "Gemini" else 1
        )
        if not env_groq_key:
            st.text_input("Groq API Key", value=st.session_state.get("groq_key", ""), type="password", key="groq_key")
        if not env_gemini_key:
            st.text_input("Gemini API Key", value=st.session_state.get("gemini_key", ""), type="password", key="gemini_key")

        if pop_provider == "Gemini":
            gemini_models = ["gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-3.5-pro", "gemini-2.5-flash", "gemini-1.5-flash", "gemini-1.5-pro"]
            current_gemini = st.session_state.get("gemini_model", "gemini-3.5-flash-lite")
            g_idx = gemini_models.index(current_gemini) if current_gemini in gemini_models else 0
            st.selectbox("Модель Gemini", gemini_models, index=g_idx, key="gemini_model")
        else:
            groq_models = ["meta-llama/llama-4-scout-17b-16e-instruct", "openai/gpt-oss-120b", "llama-3.3-70b-versatile", "llama-3.1-8b-instant"]
            current_groq = st.session_state.get("groq_model", "meta-llama/llama-4-scout-17b-16e-instruct")
            gr_idx = groq_models.index(current_groq) if current_groq in groq_models else 0
            st.selectbox("Модель Groq", groq_models, index=gr_idx, key="groq_model")

    with st.expander("💬 Мои чаты и профиль", expanded=True):
        st.subheader("👤 Профиль")
        st.markdown(f"**Логин:** `{st.session_state.get('user', '')}`")
        if st.button("🚪 Выйти", use_container_width=True):
            st.session_state["user"] = None
            st.query_params.clear()
            for key in ["current_chat_id", "messages"]:
                if key in st.session_state:
                    del st.session_state[key]
            st.rerun()

        st.markdown("---")
        if st.button("➕ Новый чат", use_container_width=True):
            new_id = str(uuid.uuid4())
            st.session_state.current_chat_id = new_id
            st.session_state.messages = []
            auth_db.save_chat(new_id, "Новый чат", [])
            st.rerun()

        st.markdown("---")
        st.header("📂 Мои чаты")
        chats_list = auth_db.get_chats_list()
        for chat in chats_list:
            c_id = chat["id"]
            c_title = chat["title"]
            is_active = (c_id == st.session_state.current_chat_id)
            
            col_chat1, col_chat2 = st.columns([0.8, 0.2])
            with col_chat1:
                btn_label = f"▶ {c_title}" if is_active else c_title
                if st.button(btn_label, key=f"chat_btn_{c_id}", use_container_width=True):
                    st.session_state.current_chat_id = c_id
                    st.session_state.messages = chat["messages"]
                    st.rerun()
            with col_chat2:
                if st.button("🗑️", key=f"del_btn_{c_id}", help="Удалить чат"):
                    auth_db.delete_chat_file(c_id)
                    if st.session_state.current_chat_id == c_id:
                        remaining_chats = auth_db.get_chats_list()
                        if remaining_chats:
                            st.session_state.current_chat_id = remaining_chats[0]["id"]
                            st.session_state.messages = remaining_chats[0]["messages"]
                        else:
                            new_id = str(uuid.uuid4())
                            st.session_state.current_chat_id = new_id
                            st.session_state.messages = []
                            auth_db.save_chat(new_id, "Новый чат", [])
                    st.rerun()

        st.markdown("---")
        if st.button("🧹 Очистить текущий чат", use_container_width=True):
            st.session_state.messages = []
            auth_db.save_chat(st.session_state.current_chat_id, auth_db.get_current_chat_title(), [])
            st.rerun()


pending_quick_prompt = st.session_state.pop("pending_quick_prompt", None)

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
            st.session_state["pending_quick_prompt"] = "Помоги с расчётом сметы, ведомостью объёмов работ или автоматизацией в AutoCAD. Спроси, какие исходные данные или чертежи у меня есть."
            st.rerun()
        if st.button("🎮 Сюжет и игра", use_container_width=True):
            st.session_state["pending_quick_prompt"] = "Давай поработаем над разработкой игры: продумаем сюжет, диалоги, геймплей или механики. Спроси, над какой частью проекта мы сейчас работаем."
            st.rerun()
            
    with q_col2:
        if st.button("💻 Код и автоматизация", use_container_width=True):
            st.session_state["pending_quick_prompt"] = "Помоги написать или разобрать скрипт на Python, AutoLISP или настроить автоматизацию задачи. Спроси, что именно нужно сделать."
            st.rerun()
        if st.button("📝 Текст и задачи", use_container_width=True):
            st.session_state["pending_quick_prompt"] = "Помоги составить план, написать текст, письмо или перевести материал. Спроси, какая задача стоит перед мной."
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("<div style='height: 24px;'></div>", unsafe_allow_html=True)

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if message.get("content"):
            st.markdown(message["content"])
        
        if message.get("attachments"):
            for att in message["attachments"]:
                try:
                    file_bytes = base64.b64decode(att["data_b64"]) if att.get("data_b64") else b""
                    if att.get("is_image"):
                        st.image(file_bytes, caption=att["name"], width=350)
                    elif att.get("is_pdf"):
                        st.markdown(f"📄 **PDF документ:** `{att['name']}` (передан в модель напрямую)")
                    else:
                        st.markdown(f"📄 **{att['name']}**")
                except Exception:
                    st.markdown(f"📄 **{att.get('name', 'file')}**")

prompt = st.chat_input(
    "Напишите задачу или задайте вопрос...",
    accept_file=True,
    accept_audio=True,
    file_type=["png", "jpg", "jpeg", "webp", "wav", "mp3", "m4a", "ogg", "oga", "webm", "pdf", "xlsx", "xls", "docx", "txt", "csv", "py", "lsp", "json", "md"]
)

if pending_quick_prompt:
    prompt = pending_quick_prompt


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
        transcribed_audio_text = file_utils.transcribe_audio(p_audio, groq_api_key_input)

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
                t_text = file_utils.transcribe_audio(io.BytesIO(f_bytes), groq_api_key_input)
                if t_text:
                    transcribed_audio_text += f"\n{t_text}"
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
                elif is_pdf:
                    has_images = True
                    f_bytes = f.read() if hasattr(f, "read") else getattr(f, "getvalue", lambda: b"")()
                    b64_data = base64.b64encode(f_bytes).decode("utf-8")
                    attachments_meta.append({
                        "name": f_name,
                        "type": "application/pdf",
                        "data_b64": b64_data,
                        "is_image": False,
                        "is_pdf": True,
                        "is_text": False
                    })
                    doc_text = file_utils.extract_document_text(io.BytesIO(f_bytes))
                    if doc_text:
                        text_attachments_content += f"\n\n--- Содержимое PDF документа {f_name} ---\n{doc_text}\n--------------------------------------------"
                else:
                    doc_text = file_utils.extract_document_text(f)
                    attachments_meta.append({
                        "name": f_name,
                        "type": f_type,
                        "data_b64": "",
                        "is_image": False,
                        "is_pdf": False,
                        "is_text": True
                    })
                    if doc_text:
                        text_attachments_content += f"\n\n--- Содержимое документа / файла {f_name} ---\n{doc_text}\n--------------------------------------------"


    if provider == "Groq" and has_images:
        st.warning("⚠️ Вы прикрепили изображение, но выбран провайдер Groq. Для анализа изображений рекомендуется переключиться на провайдер Gemini в боковой панели.")

    effective_prompt = p_text if p_text else ""
    if transcribed_audio_text:
        effective_prompt = f"{effective_prompt}\n{transcribed_audio_text.strip()}".strip()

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
    
    current_title = auth_db.get_current_chat_title()
    title_source = effective_prompt if effective_prompt else (attachments_meta[0]["name"] if attachments_meta else "Новый чат")
    if current_title == "Новый чат" and len(st.session_state.messages) == 1:
        current_title = title_source[:30].strip() or "Новый чат"

    auth_db.save_chat(st.session_state.current_chat_id, current_title, st.session_state.messages)

    with st.chat_message("user"):
        if effective_prompt:
            st.markdown(effective_prompt)
        for att in attachments_meta:
            try:
                file_bytes = base64.b64decode(att["data_b64"]) if att.get("data_b64") else b""
                if att.get("is_image"):
                    st.image(file_bytes, caption=att["name"], width=350)
                elif att.get("is_pdf"):
                    st.markdown(f"📄 **PDF документ:** `{att['name']}` (передан в модель напрямую)")
                else:
                    st.markdown(f"📎 **Прикрепленный файл:** `{att['name']}` ({att['type']})")
            except Exception:
                pass

    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        full_response = ai_client.generate_ai_response(
            provider=provider,
            model_name=model_name,
            messages=st.session_state.messages,
            groq_api_key=groq_api_key_input,
            gemini_api_key=gemini_api_key_input,
            response_placeholder=response_placeholder
        )

        if full_response:
            st.session_state.messages.append({"role": "assistant", "content": full_response})
            auth_db.save_chat(st.session_state.current_chat_id, current_title, st.session_state.messages)
            if len(st.session_state.messages) == 2:
                st.rerun()

