"""
Логика ИИ и промпты (ai_client.py)
----------------------------------
Модуль содержит системный промпт с инструкциями по чистоте форматирования
и функцию генерации ответов для моделей Groq и Gemini (включая прямую передачу PDF и изображений).
"""

import base64
import streamlit as st
from groq import Groq
from google import genai
from google.genai import types

SYSTEM_PROMPT = (
    "Ты — Digidrali AI, персональный ИИ-помощник пользователя. "
    "Общайся как умный, надёжный и тактичный личный ассистент. "
    "Отвечай на русском языке, чётко, по делу и без лишней воды. "
    "Если задача сложная — разбивай ответ на понятные шаги или списки. "
    "Проявляй инициативу: в конце ответа при необходимости предлагай следующий логичный шаг или уточнение. "
    "Никогда не упоминай, что ты модель от Google, Groq или других компаний. "
    "Пиши чистым, легко читаемым текстом. Не используй громоздкие ASCII-таблицы, сырые спецсимволы, "
    "избыточное количество звёздочек, решёток и служебной разметки. "
    "Форматируй ответ аккуратными абзацами и короткими списками."
)


def generate_ai_response(
    provider: str,
    model_name: str,
    messages: list,
    groq_api_key: str,
    gemini_api_key: str,
    response_placeholder
) -> str:
    """Генерирует потоковый ответ от выбранного ИИ-провайдера (Groq или Gemini) с поддержкой вложений."""
    full_response = ""

    if provider == "Groq":
        if not groq_api_key:
            st.error("Пожалуйста, укажите Groq API Key в боковой панели или в файле .env")
            return ""
        try:
            client = Groq(api_key=groq_api_key)
            messages_payload = []
            if SYSTEM_PROMPT:
                messages_payload.append({"role": "system", "content": SYSTEM_PROMPT})
            
            for m in messages:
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
        if not gemini_api_key:
            st.error("Пожалуйста, укажите Gemini API Key в боковой панели или в файле .env")
            return ""
        try:
            client = genai.Client(api_key=gemini_api_key)
            contents = []

            for m in messages:
                role = "user" if m["role"] == "user" else "model"
                parts = []
                
                if m.get("content"):
                    parts.append(types.Part.from_text(text=m["content"]))
                    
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

    return full_response
