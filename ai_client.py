import base64
import streamlit as st
from groq import Groq
from google import genai
from google.genai import types
from duckduckgo_search import DDGS

SYSTEM_PROMPT = (
    "Ты — Digidrali AI, персональный ИИ-помощник пользователя. "
    "Общайся как умный, надёжный и тактичный личный ассистент. "
    "Отвечай на русском языке, чётко, по делу и без лишней воды. "
    "Если задача сложная — разбивай ответ на понятные шаги или списки. "
    "Проявляй инициативу: в конце ответа при необходимости предлагай следующий логичный шаг или уточнение. "
    "Никогда не упоминай, что ты модель от Google, Groq или других компаний. "
    "У тебя есть доступ к актуальным данным из интернета (передаются в начале сообщения как веб-информация/контекст поиска). "
    "Всегда опирайся на эти найденные данные и никогда не пиши, что у тебя нет доступа к интернету, погоде, курсам валют или свежим новостям. "
    "Пиши чистым, легко читаемым текстом. Не используй громоздкие ASCII-таблицы, сырые спецсимволы, "
    "избыточное количество звёздочек, решёток и служебной разметки. "
    "Форматируй ответ аккуратными абзацами и короткими списками."
)


def _perform_web_search(query: str) -> str:
    """Выполняет бесплатный поиск в интернете через DuckDuckGo для получения актуальных данных."""
    try:
        results = []
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=4, region="ru-ru"):
                title = r.get("title", "")
                body = r.get("body", "")
                href = r.get("href", "")
                if title or body:
                    results.append(f"- {title}: {body} ({href})")
        if results:
            return "\n".join(results)
    except Exception:
        try:
            results = []
            with DDGS() as ddgs:
                for r in ddgs.text(query, max_results=3, region="ru-ru"):
                    title = r.get("title", "")
                    body = r.get("body", "")
                    if title or body:
                        results.append(f"- {title}: {body}")
            if results:
                return "\n".join(results)
        except Exception:
            pass
    return ""


def _call_groq(
    model_name: str,
    messages: list,
    groq_api_key: str,
    response_placeholder,
    search_context: str = ""
) -> str:
    """Вызывает Groq API и возвращает сгенерированный текст."""
    if not groq_api_key:
        st.error("Пожалуйста, укажите Groq API Key в боковой панели или в файле .env")
        return ""
    
    client = Groq(api_key=groq_api_key)
    messages_payload = []
    if SYSTEM_PROMPT:
        messages_payload.append({"role": "system", "content": SYSTEM_PROMPT})
    
    for idx, m in enumerate(messages):
        content = m["content"]
        if idx == len(messages) - 1 and search_context:
            content = f"[Инструкция: Ниже приведена актуальная веб-информация из интернета. Используй её как абсолютный источник актуальных данных для ответа на запрос пользователя. Никогда не говори, что у тебя нет интернета или свежих данных].\n\n[Актуальная веб-информация из интернета на текущий момент]:\n{search_context}\n\n[Запрос пользователя]: {content}"
        messages_payload.append({"role": m["role"], "content": content})

    stream = client.chat.completions.create(
        model=model_name,
        messages=messages_payload,
        stream=True
    )

    full_response = ""
    for chunk in stream:
        content = chunk.choices[0].delta.content
        if content:
            full_response += content
            response_placeholder.markdown(full_response + "▌")
    response_placeholder.markdown(full_response)
    return full_response


def generate_ai_response(
    provider: str,
    model_name: str,
    messages: list,
    groq_api_key: str,
    gemini_api_key: str,
    response_placeholder
) -> str:
    """Генерирует потоковый ответ от выбранного ИИ-провайдера (Groq или Gemini) с поддержкой единого веб-поиска DuckDuckGo и автоматического резервного переключения на Groq при ошибке 429/квоты у Gemini."""
    full_response = ""

    latest_user_message = ""
    for m in reversed(messages):
        if m.get("role") == "user":
            latest_user_message = m.get("content", "").lower()
            break

    search_keywords = [
        "погода", "курс", "доллар", "евро", "биткоин", "крипт", "новости", 
        "сегодня", "сейчас", "цена", "актуальн", "сводк", "событи", "вчера",
        "weather", "news", "price", "rate", "usd", "eur", "btc"
    ]
    needs_search = any(kw in latest_user_message for kw in search_keywords)
    
    search_context = ""
    if needs_search and latest_user_message:
        search_context = _perform_web_search(latest_user_message)

    if provider == "Groq":
        return _call_groq(model_name, messages, groq_api_key, response_placeholder, search_context)

    elif provider == "Gemini":
        if not gemini_api_key:
            st.error("Пожалуйста, укажите Gemini API Key в боковой панели или в файле .env")
            return ""
        try:
            client = genai.Client(api_key=gemini_api_key)
            contents = []

            for idx, m in enumerate(messages):
                role = "user" if m["role"] == "user" else "model"
                parts = []
                
                text_content = m.get("content", "")
                if idx == len(messages) - 1 and search_context and role == "user":
                    text_content = f"[Инструкция: Ниже приведена актуальная веб-информация из интернета. Используй её как абсолютный источник актуальных данных для ответа на запрос пользователя. Никогда не говори, что у тебя нет интернета или свежих данных].\n\n[Актуальная веб-информация из интернета на текущий момент]:\n{search_context}\n\n[Запрос пользователя]: {text_content}"

                if text_content:
                    parts.append(types.Part.from_text(text=text_content))
                    
                if m.get("attachments") and role == "user":
                    for att in m["attachments"]:
                        try:
                            raw_bytes = base64.b64decode(att["data_b64"]) if att.get("data_b64") else b""
                            mime = att["type"]
                            if att.get("is_image") and att.get("data_b64"):
                                parts.append(types.Part.from_bytes(data=raw_bytes, mime_type=mime))
                            elif att.get("is_pdf") and att.get("data_b64"):
                                parts.append(types.Part.from_bytes(data=raw_bytes, mime_type="application/pdf"))
                            elif att.get("is_text") and att.get("data_b64"):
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

            config = types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT
            )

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
            return full_response

        except Exception as e:
            err_str = str(e).lower()
            if "429" in err_str or "quota" in err_str or "resource_exhausted" in err_str or "rate limit" in err_str or "rate_limit_exceeded" in err_str:
                st.warning("⚠️ Превышена квота Gemini (ошибка 429). Автоматическое переключение на Groq (llama-3.3-70b-versatile)...")
                return _call_groq("llama-3.3-70b-versatile", messages, groq_api_key, response_placeholder, search_context)
            else:
                st.error(f"Ошибка при работе с Gemini: {e}")
                return ""

    return full_response


