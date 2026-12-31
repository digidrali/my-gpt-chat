"""
Обработка файлов и голоса (file_utils.py)
------------------------------------------
Модуль содержит извлечение и очистку текста из документов (txt, csv, py, lsp, json, md, pdf, xlsx, docx)
с лимитом до 200,000 символов, а также транскрипцию аудио через Groq Whisper.
"""

import os
import io
import re
import tempfile
import pypdf
import openpyxl
import docx
from groq import Groq
import streamlit as st


def extract_document_text(uploaded_file, max_chars: int = 200000) -> str:
    """
    Извлекает текст из различных форматов документов (txt, csv, py, lsp, json, md, pdf, xlsx, xls, docx).
    Производит очистку от нечитаемых управляющих символов, лишних пустых строк и пробелов.
    Ограничивает максимальный размер текста до 200 000 символов.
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
            try:
                extracted_text = file_bytes.decode("utf-8", errors="replace")
            except Exception:
                extracted_text = f"[Бинарный файл или неподдерживаемый формат: {filename}]"

    except Exception as e:
        extracted_text = f"[Ошибка при извлечении текста из файла {filename}: {e}]"

    # Clean text from unreadable control characters and extra whitespace/empty lines
    if extracted_text:
        extracted_text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]', '', extracted_text)
        extracted_text = extracted_text.replace('\r\n', '\n').replace('\r', '\n')
        lines = [line.rstrip() for line in extracted_text.split('\n')]
        extracted_text = '\n'.join(lines)
        extracted_text = re.sub(r'\n{3,}', '\n\n', extracted_text)
        extracted_text = extracted_text.strip()

    # Limit total extracted text characters to prevent context overflow (default 200,000 chars)
    if len(extracted_text) > max_chars:
        extracted_text = extracted_text[:max_chars] + f"\n\n[Текст файла обрезан, так как превысил лимит в {max_chars} символов]"

    return extracted_text


def transcribe_audio(audio_source, groq_api_key: str) -> str:
    """Транскрибирует аудиозапись с помощью Groq Whisper API."""
    if not groq_api_key:
        st.warning("⚠️ Обнаружена аудиозапись, но не указан GROQ_API_KEY для распознавания речи через Whisper.")
        return ""
    
    try:
        client = Groq(api_key=groq_api_key)
        audio_bytes = audio_source.read() if hasattr(audio_source, "read") else audio_source
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_audio:
            tmp_audio.write(audio_bytes)
            tmp_audio_path = tmp_audio.name
        
        with open(tmp_audio_path, "rb") as audio_file:
            transcript = client.audio.transcriptions.create(
                model="whisper-large-v3-turbo",
                file=audio_file
            )
            text = getattr(transcript, "text", "") or (transcript.get("text", "") if isinstance(transcript, dict) else "")
            
        try:
            os.unlink(tmp_audio_path)
        except Exception:
            pass
            
        return text.strip()
    except Exception as e:
        st.error(f"Ошибка при распознавании аудио через Groq Whisper: {e}")
        return ""
