"""
Оформление и интерфейс (styles.py)
----------------------------------
Модуль содержит кастомные стили CSS в стиле DeepSeek и правила скрытия бейджей.
"""

import streamlit as st


"""
Оформление и интерфейс (styles.py)
----------------------------------
Модуль содержит кастомные стили CSS в чистой темной теме DeepSeek.
"""

import streamlit as st


"""
Оформление и интерфейс (styles.py)
----------------------------------
Модуль содержит кастомные стили CSS в чистой темной теме DeepSeek.
"""

import streamlit as st


"""
Оформление и интерфейс (styles.py)
----------------------------------
Модуль содержит кастомные стили CSS в чистой темной теме DeepSeek.
"""

import streamlit as st


"""
Оформление и интерфейс (styles.py)
----------------------------------
Модуль содержит кастомные стили CSS в чистой темной теме DeepSeek.
"""

import streamlit as st


def apply_custom_styles() -> None:
    """Применяет чистые стили темной темы DeepSeek через st.markdown."""
    st.markdown(
        """
    <style>
        header[data-testid="stHeader"] {
            background-color: transparent !important;
        }
        [data-testid="stExpandSidebarButton"], [data-testid="collapsedControl"] {
            display: flex !important;
            visibility: visible !important;
            opacity: 1 !important;
            color: #ffffff !important;
        }
        .stMainBlockContainer {
            max-width: 800px;
            margin: 0 auto;
            padding-bottom: 120px;
        }
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        }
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
        .stChatMessage {
            border-radius: 16px;
            padding: 1rem;
            margin-bottom: 1rem;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
            border: 1px solid rgba(255, 255, 255, 0.06);
            background-color: #1e1e1e;
        }
        div.stChatInput {
            position: fixed;
            bottom: 32px;
            left: 50%;
            transform: translateX(-50%);
            width: 100%;
            max-width: 760px;
            padding: 0 16px;
            z-index: 999999;
        }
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
    """,
        unsafe_allow_html=True,
    )


    """Применяет чистые стили темной темы DeepSeek через st.markdown."""
    st.markdown(
        """
    <style>
        header[data-testid="stHeader"] {
            background-color: transparent !important;
        }
        [data-testid="stExpandSidebarButton"], [data-testid="collapsedControl"] {
            display: flex !important;
            visibility: visible !important;
            opacity: 1 !important;
            color: #ffffff !important;
        }
        .stMainBlockContainer {
            max-width: 800px;
            margin: 0 auto;
            padding-bottom: 120px;
        }
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        }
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
        .stChatMessage {
            border-radius: 16px;
            padding: 1rem;
            margin-bottom: 1rem;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
            border: 1px solid rgba(255, 255, 255, 0.06);
            background-color: #1e1e1e;
        }
        div.stChatInput {
            position: fixed;
            bottom: 32px;
            left: 50%;
            transform: translateX(-50%);
            width: 100%;
            max-width: 760px;
            padding: 0 16px;
            z-index: 999999;
        }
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
    """,
        unsafe_allow_html=True,
    )


    st.markdown(
        """
    <script>
        function clearStreamlitSuffix() {
            try {
                if (window.parent && window.parent.document && window.parent.document.title) {
                    if (window.parent.document.title.includes("· Streamlit")) {
                        window.parent.document.title = "Digidrali AI";
                    }
                }
            } catch(e) {}
            try {
                if (window.document && window.document.title) {
                    if (window.document.title.includes("· Streamlit")) {
                        window.document.title = "Digidrali AI";
                    }
                }
            } catch(e) {}
        }

        function injectHideStyles(doc) {
            try {
                if (!doc || doc.getElementById('digidrali-hide-badges')) return;
                const styleEl = doc.createElement('style');
                styleEl.id = 'digidrali-hide-badges';
                styleEl.innerHTML = `
                    [data-testid="manage-app-button"],
                    .stAppDeployButton,
                    viewer-badge,
                    [class*="viewerBadge"],
                    [class*="StatusWidget"],
                    a[href*="streamlit.io/cloud"],
                    button[title*="Manage app"] {
                        display: none !important;
                        visibility: hidden !important;
                        opacity: 0 !important;
                        pointer-events: none !important;
                    }
                `;
                (doc.head || doc.documentElement).appendChild(styleEl);
            } catch(e) {}
        }

        function removeBadgesDOM(doc) {
            try {
                if (!doc) return;
                const selectors = [
                    '[data-testid="manage-app-button"]',
                    '.stAppDeployButton',
                    'viewer-badge',
                    '[class*="viewerBadge"]',
                    '[class*="StatusWidget"]',
                    'a[href*="streamlit.io/cloud"]',
                    'button[title*="Manage app"]'
                ];
                
                selectors.forEach(sel => {
                    const els = doc.querySelectorAll(sel);
                    els.forEach(el => {
                        if (!el.closest('.stChatInput') && !el.closest('[data-testid="stSidebar"]')) {
                            el.remove();
                        }
                    });
                });

                const allElements = doc.querySelectorAll('button, a');
                allElements.forEach(el => {
                    if (el.closest('.stChatInput') || el.closest('[data-testid="stSidebar"]')) return;
                    const text = (el.textContent || '').trim();
                    const title = (el.getAttribute('title') || '').toLowerCase();
                    const ariaLabel = (el.getAttribute('aria-label') || '').toLowerCase();
                    
                    if (
                        title.includes('manage app') ||
                        ariaLabel.includes('manage app') ||
                        text === 'Manage app' ||
                        text.includes('Hosted with Streamlit')
                    ) {
                        el.remove();
                    }
                });
            } catch(e) {}
        }

        function runAll() {
            clearStreamlitSuffix();
            try {
                injectHideStyles(document);
                removeBadgesDOM(document);
            } catch(e) {}
            try {
                if (window.parent && window.parent.document) {
                    injectHideStyles(window.parent.document);
                    removeBadgesDOM(window.parent.document);
                }
            } catch(e) {}
        }

        runAll();
        setInterval(runAll, 300);

        const observer = new MutationObserver(runAll);
        try {
            if (window.document) {
                observer.observe(window.document.documentElement || window.document.body, { subtree: true, childList: true, characterData: true });
            }
        } catch(e) {}
        try {
            if (window.parent && window.parent.document) {
                observer.observe(window.parent.document.documentElement || window.parent.document.body, { subtree: true, childList: true, characterData: true });
            }
        } catch(e) {}
    </script>
    """,
        unsafe_allow_html=True,
    )


    st.markdown(
        """
    <style>
        [data-testid="stDecoration"], .viewerBadge_container__r5tak, .styles_viewerBadge__CvC9N, footer, #MainMenu {
            display: none !important;
            visibility: hidden !important;
            opacity: 0 !important;
            pointer-events: none !important;
        }
        [data-testid="manage-app-button"], .stAppDeployButton, viewer-badge, .viewerBadge_container__r5tak, a[href*="streamlit.io/cloud"], iframe[title*="streamlit"], div[class*="viewerBadge"], button[title*="Manage app"], [class*="StatusWidget"] {
            display: none !important;
            visibility: hidden !important;
            opacity: 0 !important;
            pointer-events: none !important;
        }
        header[data-testid="stHeader"] {
            background-color: transparent !important;
        }
        [data-testid="stExpandSidebarButton"], [data-testid="collapsedControl"] {
            display: flex !important;
            visibility: visible !important;
            opacity: 1 !important;
            color: #ffffff !important;
        }
        .stMainBlockContainer {
            max-width: 800px;
            margin: 0 auto;
            padding-bottom: 120px;
        }
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        }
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
        .stChatMessage {
            border-radius: 16px;
            padding: 1rem;
            margin-bottom: 1rem;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
            border: 1px solid rgba(0, 0, 0, 0.06);
        }
        div.stChatInput {
            position: fixed;
            bottom: 32px;
            left: 50%;
            transform: translateX(-50%);
            width: 100%;
            max-width: 760px;
            padding: 0 16px;
            z-index: 999999;
        }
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
    """,
        unsafe_allow_html=True,
    )
