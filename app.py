from __future__ import annotations

import html
import json
import os
import re
from datetime import datetime, timezone
from urllib import error, request

import pandas as pd
import streamlit as st
try:
    from streamlit.errors import StreamlitSecretNotFoundError
except ImportError:
    StreamlitSecretNotFoundError = Exception
try:
    from pymongo import MongoClient
except ModuleNotFoundError:
    MongoClient = None

from ai_tools_data import CATEGORY_NOTES, QUICK_START_PACKS, TOOL_CATEGORIES

st.set_page_config(
    page_title="GENTLE ERROR",
    page_icon="GE",
    layout="wide",
    initial_sidebar_state="collapsed",
)

GMAIL_PATTERN = re.compile(r"^[A-Za-z0-9._%+-]+@gmail\.com$", re.IGNORECASE)
DEFAULT_GEMINI_MODEL = "gemini-3-flash-preview"


def inject_styles() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700;800;900&display=swap');

        :root {
            --bg: #020202;
            --panel: rgba(10, 10, 10, 0.96);
            --panel-soft: rgba(18, 18, 18, 0.92);
            --line: rgba(255, 255, 255, 0.14);
            --text: #ffffff;
            --muted: #b6b6b6;
            --accent: #ffffff;
            --shadow: rgba(0, 0, 0, 0.65);
        }

        html, body, [class*="css"] {
            font-family: "Montserrat", sans-serif;
        }

        .stApp {
            background:
                radial-gradient(circle at 50% 15%, rgba(255, 255, 255, 0.08), transparent 24%),
                radial-gradient(circle at 50% 60%, rgba(255, 255, 255, 0.04), transparent 34%),
                linear-gradient(180deg, #000000 0%, #050505 45%, #090909 100%);
            color: var(--text);
        }

        .block-container {
            max-width: 1280px;
            padding-top: 1.25rem;
            padding-bottom: 3rem;
        }

        h1, h2, h3, h4, p, span, label, li, div {
            color: var(--text);
        }

        .stTextInput > div > div > input,
        .stTextArea textarea,
        .stSelectbox [data-baseweb="select"] > div,
        .stMultiSelect [data-baseweb="select"] > div {
            background: #000000 !important;
            color: #ffffff !important;
            border-radius: 16px;
            border: 1px solid rgba(255, 255, 255, 0.18) !important;
            caret-color: #ffffff !important;
        }

        .stTextInput > label,
        .stTextArea > label,
        .stSelectbox > label,
        .stMultiSelect > label {
            color: #ffffff !important;
            font-weight: 700;
        }

        .stTextInput input::placeholder,
        .stTextArea textarea::placeholder {
            color: rgba(255, 255, 255, 0.58) !important;
        }

        .stTextArea textarea {
            min-height: 140px !important;
        }

        .stSelectbox [data-baseweb="select"] span,
        .stMultiSelect [data-baseweb="select"] span,
        .stSelectbox [data-baseweb="select"] svg,
        .stMultiSelect [data-baseweb="select"] svg {
            color: #ffffff !important;
            fill: #ffffff !important;
        }

        div[role="listbox"] {
            background: #050505 !important;
            border: 1px solid rgba(255, 255, 255, 0.18) !important;
            color: #ffffff !important;
        }

        div[role="listbox"] [role="option"] {
            background: #050505 !important;
            color: #ffffff !important;
        }

        div[role="listbox"] [role="option"]:hover,
        div[role="listbox"] [role="option"][aria-selected="true"] {
            background: #1a1a1a !important;
            color: #ffffff !important;
        }

        div[role="listbox"] * {
            color: #ffffff !important;
        }

        .stButton > button,
        div[data-testid="stFormSubmitButton"] > button {
            width: 100%;
            border-radius: 16px;
            border: 1px solid rgba(255, 255, 255, 0.2);
            background: #000000 !important;
            color: #ffffff !important;
            font-weight: 800;
            padding: 0.78rem 1rem;
            box-shadow: none;
        }

        .stButton > button:hover,
        div[data-testid="stFormSubmitButton"] > button:hover {
            border-color: rgba(255, 255, 255, 0.5);
            background: #4a4a4a !important;
            color: #ffffff !important;
        }

        .stButton > button:focus,
        div[data-testid="stFormSubmitButton"] > button:focus,
        .stButton > button:active,
        div[data-testid="stFormSubmitButton"] > button:active {
            background: #1c1c1c !important;
            color: #ffffff !important;
            border-color: rgba(255, 255, 255, 0.45);
        }

        .gate-shell,
        .hero-shell,
        .section-shell {
            position: relative;
            overflow: hidden;
            border-radius: 30px;
            border: 1px solid var(--line);
            background: linear-gradient(140deg, rgba(10, 10, 10, 0.96) 0%, rgba(2, 2, 2, 0.98) 100%);
            box-shadow: 0 28px 90px var(--shadow);
        }

        .gate-shell {
            max-width: 760px;
            margin: 4rem auto 0 auto;
            padding: 2.3rem;
        }

        .gate-shell::before,
        .hero-shell::before {
            content: "";
            position: absolute;
            inset: -20%;
            background:
                radial-gradient(circle at center, rgba(255, 255, 255, 0.12), transparent 24%),
                radial-gradient(circle at center, rgba(255, 255, 255, 0.05), transparent 38%);
            animation: heroPulse 7.5s ease-in-out infinite;
            pointer-events: none;
        }

        .gate-kicker,
        .hero-kicker {
            position: relative;
            z-index: 1;
            display: inline-flex;
            align-items: center;
            gap: 0.5rem;
            padding: 0.5rem 0.82rem;
            border-radius: 999px;
            border: 1px solid rgba(255, 255, 255, 0.18);
            background: rgba(255, 255, 255, 0.04);
            color: #ffffff;
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.18em;
            text-transform: uppercase;
            margin-bottom: 1rem;
        }

        .gate-title,
        .hero-title {
            position: relative;
            z-index: 1;
            font-size: clamp(3rem, 7vw, 6.4rem);
            line-height: 0.92;
            font-weight: 900;
            letter-spacing: -0.06em;
            margin: 0;
            text-transform: uppercase;
            animation: syncFloat 7.5s ease-in-out infinite;
        }

        .gate-title span,
        .hero-title span {
            color: transparent;
            -webkit-text-stroke: 1px rgba(255, 255, 255, 0.32);
        }

        .gate-copy,
        .hero-copy,
        .section-copy,
        .footer-note {
            position: relative;
            z-index: 1;
            color: var(--muted);
            line-height: 1.7;
        }

        .gate-form-note {
            color: var(--muted);
            font-size: 0.9rem;
            margin-top: 0.55rem;
        }

        .hero-shell {
            padding: 1.5rem;
            margin-bottom: 1.4rem;
        }

        .hero-grid {
            position: relative;
            display: flex;
            justify-content: center;
            z-index: 1;
        }

        .hero-meta {
            margin-top: 1.2rem;
            display: flex;
            gap: 0.8rem;
            flex-wrap: wrap;
            justify-content: center;
        }

        .hero-pill {
            padding: 0.72rem 1rem;
            border-radius: 18px;
            background: rgba(255, 255, 255, 0.04);
            border: 1px solid rgba(255, 255, 255, 0.12);
            min-width: 170px;
        }

        .hero-pill strong {
            display: block;
            font-size: 1.25rem;
            color: var(--text);
        }

        .hero-pill span {
            display: block;
            margin-top: 0.15rem;
            color: var(--muted);
            font-size: 0.86rem;
        }

        .visual-shell {
            position: relative;
            min-height: 460px;
            width: 100%;
            display: flex;
            align-items: center;
            justify-content: center;
        }

        .orbital-core {
            position: relative;
            width: min(78vw, 520px);
            aspect-ratio: 1;
            border-radius: 50%;
            animation: syncFloat 7.5s ease-in-out infinite;
            display: flex;
            align-items: center;
            justify-content: center;
        }

        .orbital-core::before,
        .orbital-core::after {
            content: "";
            position: absolute;
            inset: 0;
            border-radius: 50%;
            border: 1px solid rgba(255, 255, 255, 0.18);
        }

        .orbital-core::after {
            inset: 8%;
            border-color: rgba(255, 255, 255, 0.1);
        }

        .center-mark {
            position: absolute;
            inset: 24%;
            border-radius: 50%;
            background:
                radial-gradient(circle at 50% 50%, rgba(255, 255, 255, 0.11), transparent 48%),
                linear-gradient(135deg, rgba(17, 17, 17, 0.98), rgba(0, 0, 0, 0.98));
            border: 1px solid rgba(255, 255, 255, 0.16);
            display: flex;
            align-items: center;
            justify-content: center;
            text-align: center;
            padding: 1rem;
            font-weight: 800;
            letter-spacing: 0.1em;
            color: #ffffff;
            box-shadow: 0 0 40px rgba(255, 255, 255, 0.08);
            font-size: clamp(1.2rem, 3.2vw, 2.5rem);
            line-height: 1.3;
        }

        .orbit-ring {
            position: absolute;
            inset: 8%;
            border-radius: 50%;
            border: 1px dashed rgba(255, 255, 255, 0.16);
            animation: rotateA 14s linear infinite;
        }

        .orbit-ring.ring-two {
            inset: 0%;
            animation: rotateB 18s linear infinite;
        }

        .orbit-token {
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            transform-origin: 0 0;
            padding: 0.55rem 0.8rem;
            border-radius: 24px;
            background: rgba(15, 15, 15, 0.96);
            border: 1px solid rgba(255, 255, 255, 0.16);
            box-shadow: 0 0 0 1px rgba(255, 255, 255, 0.04) inset;
            color: var(--text);
            font-size: clamp(0.74rem, 1.45vw, 1rem);
            font-weight: 800;
            letter-spacing: 0.08em;
            white-space: nowrap;
            backdrop-filter: blur(10px);
        }

        .orbit-swap {
            position: absolute;
            left: 50%;
            bottom: 9%;
            top: auto;
            transform: translateX(-50%);
            z-index: 2;
        }

        .orbit-swap-inner {
            position: relative;
            transform: none;
            animation: none;
        }

        .orbit-word {
            position: relative;
            min-width: 160px;
            min-height: 54px;
            text-align: center;
        }

        .orbit-word span {
            position: absolute;
            inset: 0;
            display: flex;
            align-items: center;
            justify-content: center;
            opacity: 0;
            animation: wordSwap 10s linear infinite;
        }

        .hero-support {
            max-width: 760px;
            margin: 0.4rem auto 0 auto;
            text-align: center;
        }

        .hero-kicker {
            margin-top: 0.2rem;
        }

        @keyframes counterRotate {
            from { transform: none; }
            to { transform: none; }
        }

        @media (max-width: 920px) {
            .visual-shell {
                min-height: 360px;
            }

            .orbital-core {
                width: min(88vw, 410px);
            }

            .center-mark {
                inset: 27%;
                font-size: 1rem;
                padding: 0.7rem;
            }

            .orbit-word {
                min-width: 138px;
                min-height: 48px;
            }

            .hero-pill {
                min-width: calc(50% - 0.5rem);
                flex: 1 1 140px;
            }

            .gate-shell,
            .hero-shell,
            .section-shell {
                border-radius: 24px;
            }

            .block-container {
                padding-top: 0.8rem;
                padding-bottom: 2rem;
            }
        }

        @media (max-width: 640px) {
            .gate-shell {
                margin-top: 1.25rem;
                padding: 1.25rem;
            }

            .hero-shell {
                padding: 1rem 0.7rem 1.2rem;
            }

            .visual-shell {
                min-height: 320px;
            }

            .orbital-core {
                width: min(92vw, 340px);
            }

            .center-mark {
                inset: 28%;
                font-size: 0.92rem;
                letter-spacing: 0.08em;
            }

            .orbit-token {
                padding: 0.48rem 0.72rem;
                border-radius: 18px;
                font-size: 0.68rem;
            }

            .orbit-word {
                min-width: 110px;
                min-height: 42px;
            }

            .hero-support {
                padding: 0 0.35rem;
            }

            .hero-pill {
                min-width: 100%;
            }

            .section-title {
                font-size: 1.45rem;
            }
        }
        .orbit-word span:nth-child(1) { animation-delay: 0s; }
        .orbit-word span:nth-child(2) { animation-delay: 2s; }
        .orbit-word span:nth-child(3) { animation-delay: 4s; }
        .orbit-word span:nth-child(4) { animation-delay: 6s; }
        .orbit-word span:nth-child(5) { animation-delay: 8s; }

        .section-shell {
            padding: 1.4rem 1.4rem 1rem;
            margin-top: 1rem;
        }

        .section-title {
            font-size: 2rem;
            font-weight: 800;
            letter-spacing: -0.04em;
            margin: 0 0 0.35rem 0;
        }

        div[data-testid="stExpander"] {
            border: 1px solid var(--line);
            border-radius: 18px;
            background: rgba(10, 10, 10, 0.95);
            margin-bottom: 0.8rem;
        }

        div[data-testid="stExpander"] summary {
            font-size: 1rem;
            font-weight: 700;
        }

        .pack-card {
            background: linear-gradient(145deg, rgba(14, 14, 14, 0.98), rgba(2, 2, 2, 0.96));
            border: 1px solid var(--line);
            border-radius: 22px;
            padding: 1.3rem;
            min-height: 210px;
        }

        .pack-name {
            font-size: 1.35rem;
            font-weight: 800;
            letter-spacing: -0.03em;
        }

        .pack-tag {
            color: #ffffff;
            font-size: 0.85rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            margin-top: 0.25rem;
            opacity: 0.8;
        }

        .pack-copy {
            margin-top: 0.9rem;
            color: var(--muted);
            line-height: 1.7;
        }

        .pack-list {
            margin-top: 0.9rem;
            color: var(--text);
            font-size: 0.95rem;
            line-height: 1.7;
        }

        @keyframes heroPulse {
            0%, 100% { transform: scale(1); opacity: 0.7; }
            50% { transform: scale(1.08); opacity: 1; }
        }

        @keyframes syncFloat {
            0%, 100% { transform: translateY(0px); }
            50% { transform: translateY(-10px); }
        }

        @keyframes rotateA {
            from { transform: rotate(0deg); }
            to { transform: rotate(360deg); }
        }

        @keyframes rotateB {
            from { transform: rotate(360deg); }
            to { transform: rotate(0deg); }
        }

        @keyframes wordSwap {
            0% { opacity: 0; }
            5% { opacity: 1; }
            18% { opacity: 1; }
            23% { opacity: 0; }
            100% { opacity: 0; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def build_tool_dataframe() -> pd.DataFrame:
    rows: list[dict[str, str]] = []
    for section, tools in TOOL_CATEGORIES.items():
        for tool in tools:
            rows.append(
                {
                    "Tool Name": tool["name"],
                    "URL": tool["url"],
                    "Category": tool["type"],
                    "Description": tool["description"],
                    "Pricing": tool["pricing"],
                    "Section": section,
                }
            )
    return pd.DataFrame(rows)


def filter_dataframe(dataframe: pd.DataFrame, selected_section: str, query: str) -> pd.DataFrame:
    filtered = dataframe.copy()
    if selected_section != "All Categories":
        filtered = filtered[filtered["Section"] == selected_section]

    if query:
        mask = (
            filtered["Tool Name"].str.contains(query, case=False, na=False)
            | filtered["Category"].str.contains(query, case=False, na=False)
            | filtered["Description"].str.contains(query, case=False, na=False)
        )
        filtered = filtered[mask]

    return filtered.reset_index(drop=True)


def render_dataframe(dataframe: pd.DataFrame, height: int = 420) -> None:
    if dataframe.empty:
        st.info("No tools matched that filter yet. Try a broader keyword or switch back to all categories.")
        return

    st.dataframe(
        dataframe,
        width="stretch",
        hide_index=True,
        height=height,
        column_config={
            "Tool Name": st.column_config.TextColumn("Tool Name", width="medium"),
            "URL": st.column_config.LinkColumn("URL", display_text="Open"),
            "Category": st.column_config.TextColumn("Category", width="small"),
            "Description": st.column_config.TextColumn("Description", width="large"),
            "Pricing": st.column_config.TextColumn("Pricing", width="small"),
            "Section": None,
        },
    )


def render_pack(pack: dict[str, object], lookup: dict[str, dict[str, str]]) -> None:
    rendered_names = []
    for name in pack["tools"]:
        tool = lookup.get(name)
        if tool:
            rendered_names.append(
                f'<a href="{html.escape(tool["url"])}" target="_blank" style="color:#ffffff;text-decoration:none;border-bottom:1px solid rgba(255,255,255,0.2);">{html.escape(name)}</a>'
            )
        else:
            rendered_names.append(html.escape(name))

    st.markdown(
        f"""
        <div class="pack-card">
            <div class="pack-name">{html.escape(pack["name"])}</div>
            <div class="pack-tag">{html.escape(pack["tagline"])}</div>
            <div class="pack-copy">{html.escape(pack["description"])}</div>
            <div class="pack-list">{", ".join(rendered_names)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def is_valid_gmail(email: str) -> bool:
    return bool(GMAIL_PATTERN.match(email.strip()))


def get_firebase_config() -> tuple[str | None, str | None, str | None]:
    try:
        api_key = st.secrets.get("FIREBASE_API_KEY") or st.secrets.get("firebase_api_key")
        project_id = st.secrets.get("FIREBASE_PROJECT_ID") or st.secrets.get("firebase_project_id")
        auth_domain = st.secrets.get("FIREBASE_AUTH_DOMAIN") or st.secrets.get("firebase_auth_domain")
        return api_key, project_id, auth_domain
    except StreamlitSecretNotFoundError:
        return None, None, None


def get_gemini_config() -> tuple[str | None, str]:
    try:
        api_key = (
            st.session_state.get("gemini_api_key")
            or st.secrets.get("GEMINI_API_KEY")
            or st.secrets.get("gemini_api_key")
            or os.environ.get("GEMINI_API_KEY")
            or st.secrets.get("FIREBASE_API_KEY")
            or st.secrets.get("firebase_api_key")
        )
        model = (
            st.session_state.get("gemini_model")
            or st.secrets.get("GEMINI_MODEL")
            or DEFAULT_GEMINI_MODEL
        )
        return api_key, model
    except StreamlitSecretNotFoundError:
        return None, DEFAULT_GEMINI_MODEL


def is_gemini_connected() -> bool:
    api_key, _ = get_gemini_config()
    return bool(api_key)


def get_realtime_database_url() -> str | None:
    try:
        return (
            st.secrets.get("FIREBASE_DATABASE_URL")
            or st.secrets.get("firebase_database_url")
            or st.secrets.get("REALTIME_DATABASE_URL")
            or st.secrets.get("realtime_database_url")
        )
    except StreamlitSecretNotFoundError:
        return None


def get_mongodb_uri() -> str | None:
    try:
        return st.secrets.get("MONGODB_URI") or st.secrets.get("mongodb_uri")
    except StreamlitSecretNotFoundError:
        return None


def save_email_to_mongodb(email: str) -> tuple[bool, str]:
    mongodb_uri = get_mongodb_uri()
    if not mongodb_uri:
        return False, "MongoDB URI not configured."
    if "<username>" in mongodb_uri or "<password>" in mongodb_uri:
        return False, "MongoDB URI still contains placeholder username/password values."
    if MongoClient is None:
        return False, "PyMongo is not installed in this environment yet."

    client = None
    try:
        client = MongoClient(mongodb_uri, serverSelectionTimeoutMS=8000)
        database = client.get_default_database()
        collection = database["waitlist"]
        collection.insert_one(
            {
                "email": email.strip().lower(),
                "source": "gentle_error_waitlist",
                "createdAt": datetime.now(timezone.utc),
            }
        )
        db_name = getattr(database, "name", "default")
        return True, f"Saved to MongoDB database `{db_name}`."
    except Exception as exc:  # noqa: BLE001
        return False, f"MongoDB error: {exc}"
    finally:
        if client is not None:
            client.close()


def save_email_to_realtime_database(email: str) -> tuple[bool, str]:
    database_url = get_realtime_database_url()
    if not database_url:
        return False, "Realtime Database URL not configured."

    endpoint = f"{database_url.rstrip('/')}/waitlist.json"
    payload = {
        "email": email.strip().lower(),
        "source": "gentle_error_waitlist",
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    req = request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with request.urlopen(req, timeout=10) as response:
            if 200 <= response.status < 300:
                return True, "Saved to Firebase Realtime Database."
            return False, f"Realtime Database returned status {response.status}."
    except error.HTTPError as exc:
        details = exc.read().decode("utf-8", errors="ignore")
        return False, f"Realtime Database error: {details or exc.reason}"
    except Exception as exc:  # noqa: BLE001
        return False, f"Could not reach Realtime Database: {exc}"


def save_email_to_firebase(email: str) -> tuple[bool, str]:
    api_key, project_id, _auth_domain = get_firebase_config()
    if not api_key or not project_id:
        return False, "Firebase not connected yet. Add `FIREBASE_API_KEY` and `FIREBASE_PROJECT_ID` in Streamlit secrets."

    payload = {
        "fields": {
            "email": {"stringValue": email.strip().lower()},
            "source": {"stringValue": "gentle_error_waitlist"},
            "createdAt": {"timestampValue": datetime.now(timezone.utc).isoformat()},
        }
    }
    endpoint = f"https://firestore.googleapis.com/v1/projects/{project_id}/databases/(default)/documents/waitlist"
    req = request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
        method="POST",
    )

    try:
        with request.urlopen(req, timeout=10) as response:
            if 200 <= response.status < 300:
                return True, "Saved to Firebase."
            return False, f"Firebase returned status {response.status}."
    except error.HTTPError as exc:
        details = exc.read().decode("utf-8", errors="ignore")
        return False, f"Firebase error: {details or exc.reason}"
    except Exception as exc:  # noqa: BLE001
        return False, f"Could not reach Firebase: {exc}"


def save_email(email: str) -> tuple[bool, str]:
    database_url = get_realtime_database_url()
    if database_url:
        saved, message = save_email_to_realtime_database(email)
        if saved:
            return saved, message
        if "not configured" not in message.lower():
            return saved, message

    mongodb_uri = get_mongodb_uri()
    if mongodb_uri:
        saved, message = save_email_to_mongodb(email)
        if saved:
            return saved, message
        if "placeholder" not in message.lower():
            return saved, message

    return save_email_to_firebase(email)


def build_ai_context() -> str:
    lines: list[str] = []
    for section, tools in TOOL_CATEGORIES.items():
        lines.append(f"{section}:")
        for tool in tools:
            lines.append(
                f"- {tool['name']} | {tool['type']} | {tool['pricing']} | {tool['description']} | {tool['url']}"
            )
    return "\n".join(lines)


def recommend_tools_locally(user_prompt: str, max_results: int = 8) -> str:
    query = user_prompt.lower()
    prompt_terms = [term for term in re.findall(r"\w+", query) if len(term) > 1]
    scores: list[tuple[int, dict[str, str], str]] = []

    synonym_groups = {
        "code": ["code", "coding", "programming", "developer", "python", "js", "java", "dev"],
        "image": ["image", "images", "art", "visual", "design", "graphic", "photo", "creative"],
        "video": ["video", "motion", "film", "camera", "clip"],
        "audio": ["audio", "voice", "podcast", "sound", "music", "transcribe"],
        "write": ["write", "writing", "copy", "blog", "content", "email", "grammar"],
        "data": ["data", "analytics", "analysis", "model", "ml", "machine", "science", "eda"],
        "productivity": ["productivity", "automation", "workflow", "schedule", "plan", "task"],
        "website": ["website", "site", "landing", "web"],
        "agent": ["agent", "automation", "assistant", "auto"],
        "research": ["research", "search", "source", "study", "reference"],
    }

    active_topics = [topic for topic, terms in synonym_groups.items() if any(term in query for term in terms)]

    for section, tools in TOOL_CATEGORIES.items():
        section_lower = section.lower()
        for tool in tools:
            combined = " ".join(
                [tool["name"], tool["type"], tool["description"], section]
            ).lower()
            score = 0

            for term in prompt_terms:
                if term in tool["name"].lower():
                    score += 5
                elif term in tool["type"].lower():
                    score += 3
                elif term in combined:
                    score += 1

            for topic in active_topics:
                if topic in section_lower or topic in tool["type"].lower() or any(term in combined for term in synonym_groups[topic]):
                    score += 2

            if any(tool["name"].lower() == term for term in prompt_terms):
                score += 5

            if section_lower in query:
                score += 3

            scores.append((score, tool, section))

    scores.sort(key=lambda item: (item[0], item[2], item[1]["name"]), reverse=True)
    selected = [item for item in scores if item[0] > 0]
    if not selected:
        selected = scores

    selected = selected[:max_results]

    if not selected:
        return "I couldn't find a strong match in the local directory, but the full tool catalog is available below."

    lines = ["Here are some recommended tools from the local directory based on your request:\n"]
    for score, tool, section in selected:
        lines.append(
            f"- {tool['name']} ({section}) — {tool['description']} [{tool['url']} ]"
        )
    return "\n".join(lines)


def extract_gemini_text(payload: dict) -> str:
    candidates = payload.get("candidates", [])
    for candidate in candidates:
        content = candidate.get("content", {})
        for part in content.get("parts", []):
            text = part.get("text")
            if text:
                return text
    return ""


def ask_gemini_about_tools(user_prompt: str) -> tuple[bool, str]:
    api_key, model_name = get_gemini_config()
    if not api_key:
        return True, recommend_tools_locally(user_prompt)

    prompt = f"""
You are the Gentle Error AI guide inside an AI tools directory.
Use only the curated tools listed below.
Recommend specific tools with short reasons, mention categories when useful, and include direct URLs from the dataset.
If the request is broad, give a short shortlist of 5 to 8 tools.
If the request is specific, tailor the answer and avoid made-up tools.

Curated directory:
{build_ai_context()}

User request:
{user_prompt.strip()}
""".strip()

    endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"
    req = request.Request(
        endpoint,
        data=json.dumps(
            {
                "contents": [
                    {
                        "role": "user",
                        "parts": [{"text": prompt}],
                    }
                ]
            }
        ).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        },
        method="POST",
    )

    try:
        with request.urlopen(req, timeout=25) as response:
            data = json.loads(response.read().decode("utf-8"))
            text = extract_gemini_text(data)
            if text:
                return True, text
            return False, "Gemini returned a response, but no readable text was found."
    except error.HTTPError as exc:
        details = exc.read().decode("utf-8", errors="ignore")
        return False, f"Gemini API error: {details or exc.reason}"
    except Exception as exc:  # noqa: BLE001
        return False, f"Could not reach Gemini: {exc}"


def render_email_gate() -> None:
    st.markdown(
        """
        <section class="gate-shell">
            <div class="gate-kicker">Gmail Access Only</div>
            <h1 class="gate-title">GENTLE<br><span>ERROR</span></h1>
            <div class="gate-copy">
                Enter a Gmail address to unlock the AI tools directory. No password, no extra steps,
                just one clean email gate before the website opens.
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    with st.form("gmail_gate", clear_on_submit=False):
        email = st.text_input("Enter your Gmail", placeholder="you@gmail.com")
        submitted = st.form_submit_button("Unlock Website")

    st.caption("When Firebase is connected, each Gmail submission can be stored in your Firestore collection.")

    if submitted:
        email = email.strip()
        if not is_valid_gmail(email):
            st.error("Please enter a valid Gmail address ending in `@gmail.com`.")
            st.stop()

        st.session_state["access_granted"] = True
        st.session_state["visitor_email"] = email
        saved, message = save_email(email)
        if saved:
            st.success(f"Access granted for {email}. {message}")
        else:
            st.info(f"Access granted for {email}. {message}")
        st.rerun()

    st.stop()


inject_styles()

if "access_granted" not in st.session_state:
    st.session_state["access_granted"] = False

if not st.session_state["access_granted"]:
    render_email_gate()

all_tools = build_tool_dataframe()
tool_lookup = {
    row["Tool Name"]: {
        "url": row["URL"],
        "category": row["Category"],
        "description": row["Description"],
        "pricing": row["Pricing"],
        "section": row["Section"],
    }
    for _, row in all_tools.iterrows()
}

total_tools = len(all_tools)
category_count = len(TOOL_CATEGORIES)
pack_count = len(QUICK_START_PACKS)
viewer_email = st.session_state.get("visitor_email", "")

st.markdown(
    f"""
    <section class="hero-shell">
        <div class="hero-grid">
            <div class="visual-shell">
                <div class="orbital-core">
                    <div class="orbit-ring"></div>
                    <div class="orbit-ring ring-two"></div>
                    <div class="orbit-swap">
                        <div class="orbit-swap-inner orbit-token orbit-word">
                            <span>CHAT</span>
                            <span>CODE</span>
                            <span>VIDEO</span>
                            <span>DISCOVER</span>
                            <span>CREATE</span>
                        </div>
                    </div>
                    <div class="center-mark">GENTLE<br/>ERROR</div>
                </div>
            </div>
        </div>
        <div class="hero-support">
            <div class="hero-kicker">Instagram AI Directory</div>
            <div class="hero-copy">
                A phone-first monochrome AI tools page with Gmail access, direct links, category browsing, and Gemini-powered suggestions.
            </div>
            <div class="hero-meta">
                <div class="hero-pill"><strong>{total_tools}+</strong><span>AI tool links curated</span></div>
                <div class="hero-pill"><strong>{category_count}</strong><span>Browseable categories</span></div>
                <div class="hero-pill"><strong>{pack_count}</strong><span>Quick-start stacks</span></div>
                <div class="hero-pill"><strong>{html.escape(viewer_email)}</strong><span>Current unlocked Gmail</span></div>
            </div>
        </div>
    </section>
    """,
    unsafe_allow_html=True,
)

controls_left, controls_right = st.columns([1.4, 1])
with controls_left:
    query = st.text_input("Search tools, types, or use-cases", placeholder="Try: video, chatbot, ecommerce, design...")
with controls_right:
    selected_section = st.selectbox("Category focus", ["All Categories", *TOOL_CATEGORIES.keys()])

filtered_tools = filter_dataframe(all_tools, selected_section, query)

gemini_connected = is_gemini_connected()

st.markdown(
    """
    <section class="section-shell">
        <div class="section-title">Ask Gentle Error AI</div>
        <div class="section-copy">
            Use Google AI to get a fast shortlist from the curated directory, like the best free video tools, creator stacks, or automation picks.
        </div>
    </section>
    """,
    unsafe_allow_html=True,
)

if not gemini_connected:
    st.info(
        "Gemini is not connected yet. The page will still return local tool suggestions, but add `GEMINI_API_KEY` to `.streamlit/secrets.toml` or set the `GEMINI_API_KEY` environment variable to enable Gemini AI."
    )
    with st.expander("Connect Gemini API", expanded=True):
        gemini_key_input = st.text_input(
            "Gemini API key",
            value=st.session_state.get("gemini_api_key", ""),
            type="password",
            help="Paste your Gemini API key here to enable AI recommendations without using secrets.toml.",
        )
        if st.button("Use this Gemini key"):
            if gemini_key_input.strip():
                st.session_state["gemini_api_key"] = gemini_key_input.strip()
                st.experimental_rerun()
            else:
                st.warning("Enter a valid Gemini API key first.")

with st.form("gentle_error_ai"):
    ai_prompt = st.text_area(
        "What should the AI help with?",
        placeholder="Example: I need the best free AI tools for Instagram reels, captions, and voiceovers.",
        height=120,
    )
    ai_submitted = st.form_submit_button("Ask AI")

if ai_submitted:
    if not ai_prompt.strip():
        st.warning("Add a prompt first so the AI knows what kind of tools to recommend.")
    else:
        with st.spinner("Thinking with Gemini..."):
            ok, result = ask_gemini_about_tools(ai_prompt)
        if ok:
            st.markdown(result)
        else:
            st.error(result)

st.markdown(
    """
    <section class="section-shell">
        <div class="section-title">Browse by Category</div>
        <div class="section-copy">
            Screenshot-inspired categories with direct links, concise descriptions, and pricing labels.
        </div>
    </section>
    """,
    unsafe_allow_html=True,
)

if selected_section == "All Categories" and not query:
    for section, tools in TOOL_CATEGORIES.items():
        section_df = pd.DataFrame(
            [
                {
                    "Tool Name": tool["name"],
                    "URL": tool["url"],
                    "Category": tool["type"],
                    "Description": tool["description"],
                    "Pricing": tool["pricing"],
                }
                for tool in tools
            ]
        )
        with st.expander(f"{section} ({len(tools)} tools)", expanded=False):
            st.caption(CATEGORY_NOTES[section])
            render_dataframe(section_df, height=390)
else:
    with st.expander(f"Filtered Results ({len(filtered_tools)} tools)", expanded=True):
        if selected_section != "All Categories":
            st.caption(CATEGORY_NOTES[selected_section])
        else:
            st.caption("Search results pulled from the full `GENTLE ERROR` AI directory.")
        render_dataframe(
            filtered_tools[["Tool Name", "URL", "Category", "Description", "Pricing"]],
            height=520,
        )

st.markdown(
    """
    <section class="section-shell">
        <div class="section-title">Quick-Start Packs</div>
        <div class="section-copy">
            Ready-made bundles for beginners, creators, working professionals, automation lovers, and monetization-focused pages.
        </div>
    </section>
    """,
    unsafe_allow_html=True,
)

for start_index in range(0, len(QUICK_START_PACKS), 2):
    columns = st.columns(2)
    for column, pack in zip(columns, QUICK_START_PACKS[start_index : start_index + 2]):
        with column:
            render_pack(pack, tool_lookup)

st.markdown(
    """
    <div class="footer-note">
        Gmail capture is live with Firebase Realtime Database, and Gentle Error AI recommendations are active inside the page.
    </div>
    """,
    unsafe_allow_html=True,
)
