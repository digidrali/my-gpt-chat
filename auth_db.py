"""
База данных и авторизация (auth_db.py)
--------------------------------------
Модуль содержит Supabase, HMAC-токены, экран входа/регистрации и чаты.
"""

import os, json, hashlib, hmac, re
from datetime import datetime
import streamlit as st
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

BASE_CHATS_DIR = "chats"
os.makedirs(BASE_CHATS_DIR, exist_ok=True)

SUPABASE_URL = os.getenv("SUPABASE_URL", "")
if not SUPABASE_URL:
    try:
        SUPABASE_URL = st.secrets.get("SUPABASE_URL", "")
    except Exception:
        pass

SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")
if not SUPABASE_KEY:
    try:
        SUPABASE_KEY = st.secrets.get("SUPABASE_KEY", "")
    except Exception:
        pass

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY) if SUPABASE_URL and SUPABASE_KEY else None

def create_auth_token(username: str) -> str:
    sig = hmac.new(SUPABASE_KEY.encode(), username.encode(), hashlib.sha256).hexdigest()[:16]
    return f"{username}:{sig}"

def verify_auth_token(token: str) -> str | None:
    if not token or ":" not in token: return None
    try:
        u, sig = token.split(":", 1)
        expected = hmac.new(SUPABASE_KEY.encode(), u.encode(), hashlib.sha256).hexdigest()[:16]
        if hmac.compare_digest(sig, expected) and supabase:
            if supabase.table("users").select("*").eq("username", u).execute().data:
                return u
    except Exception: pass
    return None

def sanitize_username(raw_id: str) -> str:
    cleaned = re.sub(r'[^a-zA-Z0-9\-_]', '', raw_id)
    return cleaned if cleaned else "default"

def get_user_chats_dir() -> str:
    d = os.path.join(BASE_CHATS_DIR, sanitize_username(st.session_state.get("user", "default")))
    os.makedirs(d, exist_ok=True)
    return d

def get_chats_list() -> list:
    chats = []
    ud = get_user_chats_dir()
    if os.path.exists(ud):
        for fn in os.listdir(ud):
            if fn.endswith(".json"):
                try:
                    with open(os.path.join(ud, fn), "r", encoding="utf-8") as f:
                        d = json.load(f)
                        chats.append({"id": d.get("id", fn[:-5]), "title": d.get("title", "Новый чат"), "created_at": d.get("created_at", datetime.now().isoformat()), "messages": d.get("messages", [])})
                except Exception: pass
    chats.sort(key=lambda x: x["created_at"], reverse=True)
    return chats

def save_chat(chat_id: str, title: str, messages: list) -> None:
    ud = get_user_chats_dir()
    path = os.path.join(ud, f"{chat_id}.json")
    cat = datetime.now().isoformat()
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f: cat = json.load(f).get("created_at", cat)
        except Exception: pass
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"id": chat_id, "title": title, "created_at": cat, "messages": messages}, f, ensure_ascii=False, indent=2)

def delete_chat_file(chat_id: str) -> None:
    p = os.path.join(get_user_chats_dir(), f"{chat_id}.json")
    if os.path.exists(p): os.remove(p)

def get_current_chat_title() -> str:
    if "current_chat_id" not in st.session_state: return "Новый чат"
    p = os.path.join(get_user_chats_dir(), f"{st.session_state.current_chat_id}.json")
    if os.path.exists(p):
        try:
            with open(p, "r", encoding="utf-8") as f: return json.load(f).get("title", "Новый чат")
        except Exception: pass
    return "Новый чат"

def render_auth_screen() -> None:
    st.markdown('<div class="digidrali-welcome" style="margin-top: 12vh;"><div class="digidrali-title">Digidrali AI</div><div class="digidrali-subtitle">Ваш персональный ИИ-помощник</div></div>', unsafe_allow_html=True)
    _, col2, _ = st.columns([1, 2, 1])
    with col2:
        tl, tr = st.tabs(["Вход", "Регистрация"])
        with tl:
            u = st.text_input("Логин", key="login_username")
            p = st.text_input("Пароль", type="password", key="login_password")
            if st.button("Войти", use_container_width=True):
                if not u or not p: st.error("Заполните все поля")
                elif not supabase: st.error("Supabase не настроен")
                else:
                    try:
                        resp = supabase.table("users").select("*").eq("username", u).execute()
                        if resp.data and hashlib.sha256(p.encode()).hexdigest() == resp.data[0].get("password_hash"):
                            st.session_state["user"] = u
                            st.query_params["token"] = create_auth_token(u)
                            st.success("Успешно!")
                            st.rerun()
                        else: st.error("Неверный логин или пароль")
                    except Exception as e: st.error(f"Ошибка: {e}")
        with tr:
            ru = st.text_input("Логин", key="reg_username")
            rp = st.text_input("Пароль", type="password", key="reg_password")
            rpc = st.text_input("Подтвердите пароль", type="password", key="reg_password_confirm")
            if st.button("Зарегистрироваться", use_container_width=True):
                if not ru or not rp: st.error("Заполните все поля")
                elif rp != rpc: st.error("Пароли не совпадают")
                elif not supabase: st.error("Supabase не настроен")
                else:
                    try:
                        if supabase.table("users").select("*").eq("username", ru).execute().data:
                            st.error("Логин занят")
                        else:
                            pw = hashlib.sha256(rp.encode()).hexdigest()
                            supabase.table("users").insert({"username": ru, "password_hash": pw}).execute()
                            st.session_state["user"] = ru
                            st.query_params["token"] = create_auth_token(ru)
                            st.success("Регистрация успешна!")
                            st.rerun()
                    except Exception as e: st.error(f"Ошибка: {e}")
