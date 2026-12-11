import os
import io
import json
import re
import base64
import hashlib
import html
import time
from datetime import datetime
import certifi

import pandas as pd
import requests
import streamlit as st
import streamlit.components.v1 as components
from docx import Document
from openai import OpenAI
from pypdf import PdfReader
from pptx import Presentation
from pymongo import MongoClient
from pymongo.server_api import ServerApi

# ---------------------------------
# 기본 설정
# ---------------------------------
st.set_page_config(
    page_title="Hazel",
    page_icon="🤖",
    layout="wide"
)

st.markdown("""
<style>
@import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css');

:root {
    --c-bg: #ffffff;
    --c-side: #f7f7f8;
    --c-line: #e3e3e6;
    --c-line-strong: #d4d4d8;
    --c-text: #18181b;
    --c-muted: #63636b;
    --c-hover: #ececef;
    --c-active: #e8ecf7;
    --c-active-text: #1e3f8f;
    --c-accent: #2b59c3;
    --c-accent-soft: #eef2fb;
    --c-mark: #fff3c4;
    --c-panel: #fafafb;
}

/* ── 기본: 글자 13px(theme.baseFontSize), 여백 축소 ── */
.stApp { background: var(--c-bg); color: var(--c-text); }
[data-testid="stMarkdownContainer"], .stApp button p, .stApp textarea, .stApp input, .stApp label {
    font-family: 'Pretendard Variable', Pretendard, -apple-system, 'Malgun Gothic', sans-serif !important;
}
header[data-testid="stHeader"] { background: transparent; pointer-events: none; }
header[data-testid="stHeader"] [data-testid="stToolbar"] { pointer-events: none; }
header[data-testid="stHeader"] [data-testid="stExpandSidebarButton"],
header[data-testid="stHeader"] [data-testid="stExpandSidebarButton"] * { pointer-events: auto; }
[data-testid="stToolbarActions"], [data-testid="stAppDeployButton"], [data-testid="stMainMenu"],
[data-testid="stDecoration"] { display: none !important; }
.block-container { max-width: 980px !important; padding-top: 0.5rem !important; padding-bottom: 5.5rem !important; }
h1, h2, h3, h4 { color: var(--c-text) !important; }
[data-testid="stMarkdownContainer"] p { margin-bottom: 0.45rem; }

/* ── ⑤ 상단 고정 바: 경로 · 모델 · 답변 길이 · 설정 / 도구 · 작업 모드 ── */
/* Streamlit은 컨테이너를 같은 높이의 래퍼로 감싸므로, 고정은 래퍼에 건다 */
[data-testid="stLayoutWrapper"]:has(> .st-key-app_header),
[data-testid="stElementContainer"]:has(> .st-key-app_header) { position: sticky; top: 0; z-index: 990; }
.st-key-app_header {
    background: #fff; border: 1px solid var(--c-line); border-radius: 12px;
    padding: 6px 10px 0; gap: 0.3rem !important;
    box-shadow: 0 2px 8px rgba(24, 24, 27, 0.05);
}
.st-key-app_header [data-testid="stHorizontalBlock"] { gap: 0.5rem; align-items: center; }
.st-key-app_header [data-testid="stMarkdownContainer"] p { margin: 0; }
.crumb-muted { color: var(--c-muted); font-size: 0.85rem; }
.crumb-title { font-weight: 700; font-size: 1.05rem; }
.st-key-header_model [data-baseweb="select"] > div { min-height: 30px; font-size: 0.9rem; }
.st-key-header_length [data-testid="stButtonGroup"] button { min-height: 30px; padding: 0 10px; }
.st-key-header_cfg [data-testid="stPopover"] button { min-height: 30px; }
.st-key-header_tools {
    background: var(--c-panel); border-top: 1px solid #f0f0f2;
    margin: 2px -10px 0; width: calc(100% + 20px); box-sizing: border-box;
    padding: 5px 10px 6px; border-radius: 0 0 12px 12px;
}
.bar-label { font-size: 0.8rem; font-weight: 700; color: #52525b; white-space: nowrap; }
.st-key-tool_pills button[data-variant="pills"] {
    border: 1px solid var(--c-line-strong) !important; background: #fff !important; color: #3f3f46 !important;
    min-height: 28px;
}
.st-key-tool_pills button[data-variant="pills"][data-selected="true"] {
    border-color: var(--c-accent) !important; background: var(--c-accent) !important; color: #fff !important;
}
.st-key-tool_pills button[data-variant="pills"][data-selected="true"] * { color: #fff !important; font-weight: 700; }
.st-key-tb_clear_mode button {
    border: 1.5px solid var(--c-accent) !important; background: var(--c-accent-soft) !important;
    color: var(--c-accent) !important; border-radius: 999px !important; min-height: 28px; padding: 0 10px !important;
}
.st-key-tb_clear_mode button * { color: var(--c-accent) !important; font-weight: 700; }

/* ── 사이드바 (항목 높이 34→28px) ── */
section[data-testid="stSidebar"] { background: var(--c-side) !important; border-right: 1px solid var(--c-line); }
section[data-testid="stSidebar"][aria-expanded="true"] { width: 264px !important; min-width: 264px !important; }
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: 0.1rem; }
section[data-testid="stSidebar"] hr { margin: 0.5rem 0; border-color: var(--c-line); }
[data-testid="stSidebarHeader"] { padding-bottom: 0; height: 2.6rem; }
.sb-brand { display: flex; align-items: center; gap: 8px; font-weight: 700; font-size: 1.1rem; color: #3f3f46; padding: 0 6px 4px; }
[data-testid="stLayoutWrapper"]:has(> .st-key-sb_top) { position: sticky; top: 0; z-index: 5; }
.st-key-sb_top {
    background: var(--c-side);
    padding-bottom: 8px; border-bottom: 1px solid var(--c-line); margin-bottom: 4px; gap: 0.35rem !important;
}
/* ③ 새 대화: 채운 강조색 */
.st-key-sb_new_chat button {
    background: var(--c-accent) !important; border: 0 !important; color: #fff !important;
    min-height: 36px; justify-content: center !important; border-radius: 9px !important;
}
.st-key-sb_new_chat button * { color: #fff !important; font-weight: 700 !important; }
.st-key-sb_new_chat button:hover { filter: brightness(1.08); }
.st-key-sb_filter_text input { padding: 4px 8px; font-size: 0.9rem; }
.st-key-sb_filter_period button[data-variant="pills"] { min-height: 24px; padding: 0 8px; font-size: 0.82rem; }
.st-key-sb_filter_period button[data-variant="pills"][data-selected="true"] {
    background: #18181b !important; border-color: #18181b !important; color: #fff !important;
}
.st-key-sb_filter_period button[data-variant="pills"][data-selected="true"] * { color: #fff !important; font-weight: 700; }

section[data-testid="stSidebar"] button[data-testid="stBaseButton-tertiary"],
section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"] {
    width: 100%; justify-content: flex-start; padding: 3px 8px; min-height: 28px; border-radius: 7px;
    color: var(--c-text) !important; border: none !important; background: transparent;
}
section[data-testid="stSidebar"] button[data-testid="stBaseButton-tertiary"] > div,
section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"] > div { justify-content: flex-start; }
section[data-testid="stSidebar"] button[data-testid="stBaseButton-tertiary"] p,
section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"] p {
    font-size: 0.95rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; text-align: left;
}
section[data-testid="stSidebar"] button[data-testid="stBaseButton-tertiary"]:hover { background: var(--c-hover) !important; }
/* 선택된 대화/프로젝트: 연한 강조 배경 + 굵게 */
section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"] { background: var(--c-active) !important; }
section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"] * { color: var(--c-active-text) !important; font-weight: 700; }
/* ⑥ 섹션 접기 버튼 */
[class*="st-key-sb_toggle_"] button p { font-size: 0.82rem !important; font-weight: 700; color: #52525b !important; }
.st-key-sb_proj_head [data-testid="stHorizontalBlock"] { gap: 0; align-items: center; flex-wrap: nowrap; }
.st-key-sb_new_project button { min-height: 24px !important; padding: 0 6px !important; justify-content: center !important; }
[class*="st-key-chatrow_"] [data-testid="stHorizontalBlock"] { gap: 0; align-items: center; flex-wrap: nowrap; }
[class*="st-key-chatrow_"] button p { font-size: 0.9rem !important; color: #3f3f46; }
[class*="st-key-chatdel_"] button { opacity: 0.25; min-height: 26px !important; padding: 2px 6px !important; justify-content: center !important; }
[class*="st-key-chatdel_"] button:hover { opacity: 1; }
[class*="st-key-projkids_"] { padding-left: 10px; border-left: 1px solid var(--c-line-strong); margin-left: 14px; }

/* ── 홈(빈 대화) ── */
.st-key-hero_project { margin-top: 4vh; }
.st-key-hero_project [data-testid="stCaptionContainer"] { text-align: center; }
.hero-title { text-align: center; font-size: 1.45rem; font-weight: 700; margin-top: 3vh; color: var(--c-text); }
.hero-sub { text-align: center; color: var(--c-muted); margin: 4px 0 14px; }
.input-hint { text-align: center; color: var(--c-muted); font-size: 0.82rem; margin-top: 4px; }
.st-key-quick_actions [data-testid="stHorizontalBlock"] { gap: 0.5rem; }
.st-key-quick_actions button {
    min-height: 52px; width: 100%; justify-content: flex-start; align-items: flex-start;
    border: 1px solid var(--c-line) !important; border-radius: 11px !important;
    background: #fff !important; padding: 8px 12px !important; color: var(--c-text) !important;
}
.st-key-quick_actions button > div { width: 100%; justify-content: flex-start; }
.st-key-quick_actions button span[data-has-shortcut] {
    display: flex; flex-direction: column; align-items: flex-start; gap: 6px; width: 100%;
}
.st-key-quick_actions button [data-testid="stIconMaterial"] { font-size: 1.15rem; color: #3f3f46; }
.st-key-quick_actions button p { font-size: 0.95rem; font-weight: 500; }
.st-key-quick_actions button:hover { border-color: #b8b8be !important; background: var(--c-panel) !important; }
.st-key-quick_actions button[data-testid="stBaseButton-primary"] {
    border: 1.5px solid var(--c-accent) !important; background: var(--c-accent-soft) !important;
}
.st-key-quick_actions button[data-testid="stBaseButton-primary"] * { color: var(--c-accent) !important; font-weight: 700; }

/* ── 입력창 ── */
[data-testid="stChatInput"] {
    border: 1.5px solid var(--c-line-strong) !important; border-radius: 14px !important;
    background: #fff !important; box-shadow: 0 1px 6px rgba(0,0,0,0.04);
}
[data-testid="stChatInput"]:focus-within { border-color: var(--c-accent) !important; }
[data-testid="stChatInput"] textarea { background: transparent !important; color: var(--c-text) !important; }
[data-testid="stChatInputSubmitButton"] { background: var(--c-accent) !important; color: #fff !important; border-radius: 999px !important; }
[data-testid="stBottom"] > div { background: #fff !important; }

/* ── 메시지 ── */
[data-testid="stChatMessage"] { background: transparent; padding: 0.55rem 0.4rem; gap: 0.6rem; }
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
    flex-direction: row-reverse; margin-left: auto; max-width: 80%;
    background: #f1f1f3; border-radius: 14px; padding: 0.45rem 0.9rem;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stChatMessageAvatarUser"] { display: none; }
/* ③ 답변의 핵심(굵게) = 형광펜 강조 */
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) strong {
    background: linear-gradient(transparent 58%, var(--c-mark) 58%); padding: 0 2px; font-weight: 700;
}
/* ④ 표: 테두리 + 머리글 배경 */
[data-testid="stMarkdownContainer"] table { border-collapse: collapse; border: 1px solid var(--c-line); font-size: 0.95rem; }
[data-testid="stMarkdownContainer"] th { background: #f4f4f6; font-weight: 700; color: #3f3f46; }
[data-testid="stMarkdownContainer"] th, [data-testid="stMarkdownContainer"] td { padding: 5px 10px; border: 1px solid var(--c-line); }
/* ④⑥ 접기 영역: 경계선 + 머리 배경 */
[data-testid="stExpander"] details { border: 1px solid var(--c-line) !important; border-radius: 10px !important; background: #fff; }
[data-testid="stExpander"] summary { background: var(--c-panel); border-radius: 10px; padding-top: 0.4rem; padding-bottom: 0.4rem; }
[data-testid="stExpander"] details[open] summary { border-bottom: 1px solid var(--c-line); border-radius: 10px 10px 0 0; }
[data-testid="stExpander"] summary p { font-weight: 600; font-size: 0.92rem; }
.usage-line { font-size: 0.85rem; color: var(--c-muted); }

/* ── 검색 결과 카드 ── */
.result-card { padding: 10px 12px; border: 1px solid var(--c-line); border-radius: 10px; background: #fff; margin-bottom: 8px; }
.result-title { font-weight: 600; color: var(--c-text); margin-bottom: 4px; font-size: 0.97rem; }
.result-meta { color: #555; font-size: 0.93rem; line-height: 1.5; }
.result-meta a { color: var(--c-accent); text-decoration: none; }
.result-meta a:hover { text-decoration: underline; }
.search-summary { padding: 8px 12px; border-radius: 10px; border: 1px solid var(--c-line); background: var(--c-panel); margin-bottom: 8px; }
.search-badge {
    display: inline-block; padding: 0.15rem 0.5rem; border-radius: 999px; background: var(--c-accent-soft);
    color: var(--c-active-text); font-size: 0.8rem; font-weight: 600; margin-right: 0.3rem; margin-bottom: 0.3rem;
}
.image-card { border: 1px solid var(--c-line); border-radius: 12px; overflow: hidden; background: #fff; margin-bottom: 10px; }
.image-card-meta { padding: 10px 12px 12px; }
.image-card-title { font-weight: 600; color: var(--c-text); margin-bottom: 4px; line-height: 1.4; }
.image-card-sub { color: var(--c-muted); font-size: 0.88rem; margin-bottom: 6px; }
.preview-wrap { border: 1px solid var(--c-line); border-radius: 10px; padding: 8px; background: var(--c-panel); margin-top: 6px; }

/* ── ⑦ 반응형 ── */
/* 사이드바를 접으면 펼치기 버튼이 상단 바를 가리지 않게 */
body:has(section[data-testid="stSidebar"][aria-expanded="false"]) .st-key-app_header { padding-left: 52px; }
/* 좁은 화면에서도 가로로 유지해야 하는 줄 */
.st-key-app_header [data-testid="stColumn"],
.st-key-quick_actions [data-testid="stColumn"],
[class*="st-key-chatrow_"] [data-testid="stColumn"],
.st-key-sb_proj_head [data-testid="stColumn"] { min-width: 0 !important; }
@media (max-width: 640px) {
    .block-container { padding-left: 0.6rem !important; padding-right: 0.6rem !important; padding-top: 0.4rem !important; }
    .st-key-app_header { padding-left: 52px; border-radius: 0 0 12px 12px; }
    .st-key-header_row [data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; row-gap: 4px; column-gap: 6px !important; }
    .st-key-header_row [data-testid="stColumn"]:nth-child(1) { flex: 1 1 100% !important; width: 100% !important; }
    .st-key-header_row [data-testid="stColumn"]:nth-child(1),
    .st-key-header_row [data-testid="stColumn"]:nth-child(1) * { flex-shrink: 0 !important; }
    .st-key-header_row [data-testid="stColumn"]:nth-child(1) { min-height: 22px; }
    .st-key-header_row .crumb-title { display: inline-block; max-width: 100%; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; vertical-align: bottom; }
    .st-key-header_row [data-testid="stColumn"]:nth-child(2) { flex: 1 1 0 !important; width: auto !important; }
    .st-key-header_row [data-testid="stColumn"]:nth-child(3),
    .st-key-header_row [data-testid="stColumn"]:nth-child(4) { flex: 0 0 auto !important; width: auto !important; }
    .st-key-header_length [data-testid="stButtonGroup"] button { padding: 0 8px; min-height: 36px; }
    .st-key-header_model [data-baseweb="select"] > div { min-height: 36px; }
    .st-key-header_tools [data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; row-gap: 4px; }
    .st-key-header_tools [data-testid="stColumn"] { flex: 1 1 100% !important; width: 100% !important; }
    .st-key-tool_pills [data-testid="stButtonGroup"] > div { flex-wrap: nowrap !important; overflow-x: auto; }
    .st-key-tool_pills button[data-variant="pills"] { min-height: 36px; flex: none; }
    .st-key-quick_actions [data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; }
    .st-key-quick_actions [data-testid="stColumn"] { flex: 1 1 0 !important; width: auto !important; }
    .st-key-quick_actions button { min-height: 60px; }
    [class*="st-key-chatrow_"] [data-testid="stColumn"]:first-child,
    .st-key-sb_proj_head [data-testid="stColumn"]:first-child { flex: 1 1 auto !important; width: auto !important; }
    [class*="st-key-chatrow_"] [data-testid="stColumn"]:last-child,
    .st-key-sb_proj_head [data-testid="stColumn"]:last-child { flex: 0 0 36px !important; width: 36px !important; }
    section[data-testid="stSidebar"] button[data-testid="stBaseButton-tertiary"],
    section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"] { min-height: 40px; }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) { max-width: 92%; }
    [data-testid="stChatInputSubmitButton"] { min-width: 40px; min-height: 40px; }
    .hero-title { margin-top: 1vh; }
}
</style>
""", unsafe_allow_html=True)

# ---------------------------------
# MongoDB
# ---------------------------------
@st.cache_resource
def get_db():
    mongo_uri = os.getenv("MONGODB_URI")
    mongo_db_name = os.getenv("MONGODB_DB")

    if not mongo_uri:
        try:
            mongo_uri = st.secrets["MONGODB_URI"]
        except Exception:
            mongo_uri = None

    if not mongo_db_name:
        try:
            mongo_db_name = st.secrets["MONGODB_DB"]
        except Exception:
            mongo_db_name = "my_ai_chatbot_prod"

    if not mongo_uri:
        st.error("MONGODB_URI가 없습니다. 환경변수 또는 Streamlit secrets에 설정하세요.")
        st.stop()

    client = MongoClient(
        mongo_uri,
        server_api=ServerApi("1"),
        tls=True,
        tlsCAFile=certifi.where(),
        serverSelectionTimeoutMS=5000,
        connectTimeoutMS=20000,
        socketTimeoutMS=20000,
    )
    return client[mongo_db_name]

def get_chats_col():
    return get_db()["chats"]

def get_rag_col():
    return get_db()["rag_chunks"]

def get_projects_col():
    return get_db()["projects"]

def get_user_settings_col():
    return get_db()["user_settings"]

def init_mongo():
    try:
        get_chats_col().create_index([("username", 1), ("chat_id", 1)], unique=True)
        get_chats_col().create_index([("username", 1), ("updated_at", -1)])
        get_chats_col().create_index([("username", 1), ("project_id", 1), ("updated_at", -1)])
        get_projects_col().create_index([("username", 1), ("project_id", 1)], unique=True)
        get_user_settings_col().create_index([("username", 1)], unique=True)
    except Exception as e:
        st.warning(f"MongoDB 인덱스 생성 경고: {e}")

def init_rag_index():
    """Atlas Vector Search 인덱스 생성 (이미 존재하면 무시)."""
    try:
        col = get_rag_col()
        existing = list(col.list_search_indexes())
        names = [idx.get("name") for idx in existing]
        if "rag_vector_index" not in names:
            col.create_search_index({
                "name": "rag_vector_index",
                "type": "vectorSearch",
                "definition": {
                    "fields": [
                        {
                            "type": "vector",
                            "path": "embedding",
                            "numDimensions": 1536,
                            "similarity": "cosine"
                        },
                        {
                            "type": "filter",
                            "path": "username"
                        }
                    ]
                }
            })
    except Exception:
        pass

init_mongo()
init_rag_index()

# ---------------------------------
# OpenAI / NAVER
# ---------------------------------
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    try:
        api_key = st.secrets["OPENAI_API_KEY"]
    except Exception:
        api_key = None

if not api_key:
    st.error("OPENAI_API_KEY가 없습니다. 환경변수 또는 Streamlit secrets에 설정하세요.")
    st.stop()

try:
    NAVER_CLIENT_ID = st.secrets["NAVER_CLIENT_ID"]
    NAVER_CLIENT_SECRET = st.secrets["NAVER_CLIENT_SECRET"]
except Exception:
    NAVER_CLIENT_ID = os.getenv("NAVER_CLIENT_ID", "")
    NAVER_CLIENT_SECRET = os.getenv("NAVER_CLIENT_SECRET", "")

client = OpenAI(api_key=api_key)

# ---------------------------------
# 토큰 비용 설정 (per 1M tokens, USD)
# ---------------------------------
MODEL_PRICING = {
    "gpt-4o-mini":  {"input": 0.150,  "output": 0.600},
    "gpt-4.1-mini": {"input": 0.400,  "output": 1.600},
    "gpt-4.1":      {"input": 2.000,  "output": 8.000},
    "gpt-5.4":      {"input": 2.500,  "output": 15.000},
    # GPT-6 계열 (추론 지원, reasoning tokens은 output 단가 적용)
    "gpt-6.2-sol":   {"input": 2.000,  "output": 10.000},
    "gpt-6.2-astra": {"input": 8.000,  "output": 40.000},
    # 추론 모델 (reasoning tokens은 output 단가 적용)
    "o4-mini":      {"input": 1.100,  "output": 4.400},
    "o3":           {"input": 2.000,  "output": 8.000},
}
KRW_PER_USD = 1380

# 추론 모델 집합
REASONING_MODELS = {"o4-mini", "o3"}

# Responses API 스트리밍 + reasoning.effort 를 지원하는 최신 모델
STREAMING_REASONING_MODELS = {"gpt-6.2-sol", "gpt-6.2-astra"}

REASONING_EFFORT_OPTIONS = {
    "default": ["low", "medium", "high"],
    "gpt6": ["low", "medium", "high", "xhigh", "max"],
}
REASONING_EFFORT_LABELS = {
    "low": "빠름 (low)", "medium": "균형 (medium)", "high": "깊게 (high)",
    "xhigh": "매우 깊게 (xhigh)", "max": "최대 (max)",
}

# ---------------------------------
# 여권/비자 전용 시스템 프롬프트
# ---------------------------------
PASSPORT_SYSTEM_PROMPT = """\
너는 여권, 비자, 외국인등록증 등 신분증 문서를 분석하는 전문 AI다.
이미지를 직접 판독하여 아래 항목을 추출하고, 반드시 JSON 코드블록 하나만 출력한다.
설명 텍스트, 인사말, 부가 설명 없이 ```json ... ``` 블록만 출력한다.

출력 형식 (JSON 배열, 이미지 1장당 객체 1개):
[
  {
    "file_name": "파일명",
    "doc_type": "여권 | 비자 | 외국인등록증 | 기타",
    "name": "영문 성명",
    "nationality": "국적",
    "passport_no": "여권/문서번호",
    "birth_date": "YYYY-MM-DD",
    "issue_date": "YYYY-MM-DD",
    "expiry_date": "YYYY-MM-DD",
    "visa_type": "비자 종류 (여권이면 null)",
    "stay_period": "체류기간 (없으면 null)"
  }
]

규칙:
- 이미지가 여러 장이면 배열 원소도 여러 개
- 읽기 어려운 값은 null
- 날짜는 반드시 YYYY-MM-DD 형식
"""

def is_reasoning_model(model: str) -> bool:
    return model in REASONING_MODELS

def is_streaming_reasoning_model(model: str) -> bool:
    return model in STREAMING_REASONING_MODELS

def supports_reasoning_effort(model: str) -> bool:
    return is_reasoning_model(model) or is_streaming_reasoning_model(model)

def reasoning_effort_options(model: str) -> list:
    key = "gpt6" if is_streaming_reasoning_model(model) else "default"
    return REASONING_EFFORT_OPTIONS[key]

def reasoning_kwargs(model: str, effort: str) -> dict:
    """Responses API 호출에 붙일 reasoning 파라미터 (지원 모델만)."""
    if is_streaming_reasoning_model(model) and effort in reasoning_effort_options(model):
        return {"reasoning": {"effort": effort}}
    return {}

def calc_usage_display(model: str, input_tokens: int, output_tokens: int,
                       reasoning_tokens: int = 0) -> str:
    pricing = MODEL_PRICING.get(model, {"input": 0, "output": 0})
    cost_usd = (input_tokens * pricing["input"] + output_tokens * pricing["output"]) / 1_000_000
    cost_krw = cost_usd * KRW_PER_USD
    total = input_tokens + output_tokens
    parts = [
        f"🔢 토큰: 입력 {input_tokens:,} · 출력 {output_tokens:,}"
    ]
    if reasoning_tokens:
        parts.append(f"· 추론 {reasoning_tokens:,}")
    parts.append(f"· 합계 {total:,}")
    token_str = " ".join(parts)
    cost_str = f"💰 비용: ${cost_usd:.4f} (≈ ₩{cost_krw:.1f})"
    return f"{token_str} &nbsp;|&nbsp; {cost_str}"

# ---------------------------------
# 로그인 관련
# ---------------------------------
def load_users():
    try:
        users = st.secrets.get("USERS", [])
        if isinstance(users, list) and len(users) > 0:
            return users
    except Exception:
        pass

    try:
        if os.path.exists("users.json"):
            with open("users.json", "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data
    except Exception as e:
        st.warning(f"users.json 읽기 오류: {e}")

    return []

def verify_login(username: str, password: str) -> bool:
    users = load_users()
    username = str(username).strip()

    for user in users:
        if (
            str(user.get("username", "")).strip() == username
            and str(user.get("password", "")) == password
        ):
            return True
    return False

# ---------------------------------
# 파일 읽기 함수
# ---------------------------------
def read_pdf(file):
    try:
        file.seek(0)
        reader = PdfReader(file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        return text.strip()
    except Exception as e:
        return f"[PDF 읽기 실패: {e}]"

def read_excel(file):
    try:
        file.seek(0)
        excel = pd.ExcelFile(file)
        text_parts = []
        previews = []

        for sheet_name in excel.sheet_names:
            df = pd.read_excel(excel, sheet_name=sheet_name)
            previews.append((sheet_name, df.head(20)))
            text_parts.append(f"[시트: {sheet_name}]")
            text_parts.append(df.head(50).to_string(index=False))

        return "\n\n".join(text_parts), previews
    except Exception as e:
        return f"[Excel 읽기 실패: {e}]", []

def read_csv(file):
    try:
        file.seek(0)
        df = pd.read_csv(file)
        return df.head(50).to_string(index=False), df.head(20)
    except Exception:
        try:
            file.seek(0)
            df = pd.read_csv(file, encoding="cp949")
            return df.head(50).to_string(index=False), df.head(20)
        except Exception as e:
            return f"[CSV 읽기 실패: {e}]", None

def _iter_ppt_shape_texts(shapes):
    """도형 텍스트를 재귀적으로 추출 (그룹 도형, 표 포함)."""
    for shape in shapes:
        try:
            if getattr(shape, "shape_type", None) == 6 and hasattr(shape, "shapes"):  # GROUP
                yield from _iter_ppt_shape_texts(shape.shapes)
                continue
            if getattr(shape, "has_table", False) and shape.has_table:
                for row in shape.table.rows:
                    cells = [c.text.strip() for c in row.cells]
                    if any(cells):
                        yield " | ".join(cells)
                continue
            if getattr(shape, "has_text_frame", False) and shape.has_text_frame:
                value = shape.text_frame.text.strip()
                if value:
                    yield value
        except Exception:
            continue

def read_ppt(file):
    try:
        file.seek(0)
        prs = Presentation(file)
        text = ""
        for i, slide in enumerate(prs.slides, start=1):
            slide_texts = list(_iter_ppt_shape_texts(slide.shapes))
            try:
                if slide.has_notes_slide:
                    notes = slide.notes_slide.notes_text_frame.text.strip()
                    if notes:
                        slide_texts.append(f"(노트) {notes}")
            except Exception:
                pass
            if slide_texts:
                text += f"\n[슬라이드 {i}]\n" + "\n".join(slide_texts) + "\n"
        return text.strip()
    except Exception as e:
        return f"[PPT 읽기 실패: {e}]"

def read_docx(file):
    try:
        file.seek(0)
        doc = Document(file)
        return "\n".join([p.text for p in doc.paragraphs if p.text.strip()])
    except Exception as e:
        return f"[DOCX 읽기 실패: {e}]"

def read_txt(file):
    file.seek(0)
    raw = file.getvalue()
    for enc in ("utf-8", "cp949", "euc-kr"):
        try:
            return raw.decode(enc)
        except Exception:
            pass
    return raw.decode("utf-8", errors="ignore")

RAG_FILE_TYPES = ["pdf", "docx", "pptx", "txt"]

def extract_text_for_rag(file) -> tuple[str, str]:
    """RAG 인덱싱용 텍스트 추출. (text, error_message) 반환 — 성공 시 error는 ""."""
    name = getattr(file, "name", "")
    ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""

    if ext == "ppt":
        return "", "구형 PPT(.ppt)는 지원하지 않습니다. PowerPoint에서 '다른 이름으로 저장 → .pptx'로 변환 후 올려 주세요."
    if ext not in RAG_FILE_TYPES:
        return "", f"지원하지 않는 형식입니다 (.{ext}). 지원: {', '.join(RAG_FILE_TYPES)}"

    readers = {"pdf": read_pdf, "docx": read_docx, "pptx": read_ppt, "txt": read_txt}
    text = readers[ext](file) or ""

    failure_prefixes = ("[PDF 읽기 실패", "[DOCX 읽기 실패", "[PPT 읽기 실패")
    if text.startswith(failure_prefixes):
        return "", text.strip("[]")
    if not text.strip():
        hint = " (이미지로만 된 슬라이드/스캔 문서는 텍스트를 추출할 수 없습니다)" if ext in ("pdf", "pptx") else ""
        return "", f"문서에서 텍스트를 찾지 못했습니다{hint}."
    return text, ""

def image_to_base64(file):
    file.seek(0)
    return base64.b64encode(file.getvalue()).decode()

def analyze_passport_images(files: list):
    """여권/비자 이미지 리스트를 받아 (raw_text, DataFrame | None) 반환"""
    if not files:
        return "", None

    names = ", ".join(f.name for f in files)
    content = [
        {
            "type": "input_text",
            "text": f"첨부 이미지 파일명: {names}\n위 이미지들을 분석해서 JSON으로만 출력해줘."
        }
    ]
    for f in files:
        content.append({
            "type": "input_image",
            "image_url": f"data:{f.type};base64,{image_to_base64(f)}"
        })

    try:
        resp = client.responses.create(
            model="gpt-4.1",
            input=[
                {"role": "system", "content": PASSPORT_SYSTEM_PROMPT},
                {"role": "user",   "content": content}
            ],
            stream=False
        )
        raw = resp.output_text or ""
    except Exception as e:
        return f"[API 오류: {e}]", None

    data = extract_json_block(raw)
    df   = json_to_dataframe(data)
    return raw, df

# ---------------------------------
# RAG — 문서 임베딩 & 벡터 검색
# ---------------------------------
RAG_CHUNK_SIZE = 800
RAG_CHUNK_OVERLAP = 100
RAG_EMBED_MODEL = "text-embedding-3-small"
RAG_TOP_K = 5

def chunk_text(text: str, chunk_size: int = RAG_CHUNK_SIZE, overlap: int = RAG_CHUNK_OVERLAP) -> list[str]:
    """텍스트를 overlap이 있는 청크로 분할."""
    text = text.strip()
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end].strip())
        start += chunk_size - overlap
    return [c for c in chunks if c]

def embed_texts(texts: list[str]) -> list[list[float]]:
    """OpenAI 임베딩 API로 벡터 생성 (배치)."""
    texts = [t.replace("\n", " ") for t in texts]
    response = client.embeddings.create(model=RAG_EMBED_MODEL, input=texts)
    return [item.embedding for item in response.data]

def index_document(username: str, doc_id: str, filename: str, text: str) -> int:
    """문서를 청크로 분할 → 임베딩 → MongoDB 저장. 저장된 청크 수 반환."""
    chunks = chunk_text(text)
    if not chunks:
        return 0

    col = get_rag_col()
    col.delete_many({"username": username, "doc_id": doc_id})

    batch_size = 50
    total = 0
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i:i + batch_size]
        embeddings = embed_texts(batch)
        docs = [
            {
                "username": username,
                "doc_id": doc_id,
                "filename": filename,
                "chunk_index": i + j,
                "text": batch[j],
                "embedding": embeddings[j],
                "created_at": datetime.utcnow(),
            }
            for j in range(len(batch))
        ]
        col.insert_many(docs)
        total += len(docs)

    return total

def search_rag_chunks(username: str, query: str, top_k: int = RAG_TOP_K) -> list[dict]:
    """쿼리와 가장 유사한 청크를 벡터 검색으로 반환."""
    query_vec = embed_texts([query])[0]
    pipeline = [
        {
            "$vectorSearch": {
                "index": "rag_vector_index",
                "path": "embedding",
                "queryVector": query_vec,
                "numCandidates": top_k * 10,
                "limit": top_k,
                "filter": {"username": username},
            }
        },
        {
            "$project": {
                "_id": 0,
                "filename": 1,
                "chunk_index": 1,
                "text": 1,
                "score": {"$meta": "vectorSearchScore"},
            }
        },
    ]
    try:
        return list(get_rag_col().aggregate(pipeline))
    except Exception:
        return []

def list_rag_docs(username: str) -> list[dict]:
    """사용자의 RAG 문서 목록 반환 (doc_id + filename + 청크 수)."""
    pipeline = [
        {"$match": {"username": username}},
        {"$group": {
            "_id": "$doc_id",
            "filename": {"$first": "$filename"},
            "chunks": {"$sum": 1},
            "created_at": {"$first": "$created_at"},
        }},
        {"$sort": {"created_at": -1}},
    ]
    try:
        return [
            {"doc_id": d["_id"], "filename": d["filename"], "chunks": d["chunks"]}
            for d in get_rag_col().aggregate(pipeline)
        ]
    except Exception:
        return []

def delete_rag_doc(username: str, doc_id: str):
    """RAG 문서 삭제."""
    get_rag_col().delete_many({"username": username, "doc_id": doc_id})

# ---------------------------------
# 엑셀 변환 / 구조화 데이터 추출
# ---------------------------------
def dataframe_to_excel_bytes(df: pd.DataFrame, sheet_name="result"):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        df.to_excel(writer, index=False, sheet_name=sheet_name)
    return output.getvalue()

def extract_json_block(text: str):
    if not text:
        return None

    patterns = [
        r"```json\s*(.*?)\s*```",
        r"```[\w]*\s*(\[\s*{.*?}\s*\])\s*```",
        r"```[\w]*\s*(\{\s*.*?\s*\})\s*```",
    ]

    for pattern in patterns:
        m = re.search(pattern, text, re.DOTALL)
        if m:
            candidate = m.group(1).strip()
            try:
                return json.loads(candidate)
            except Exception:
                pass

    stripped = text.strip()
    if stripped.startswith("[") or stripped.startswith("{"):
        try:
            return json.loads(stripped)
        except Exception:
            pass

    return None

def json_to_dataframe(data):
    if isinstance(data, list):
        if len(data) == 0:
            return pd.DataFrame()
        if all(isinstance(x, dict) for x in data):
            return pd.DataFrame(data)
        return pd.DataFrame({"value": data})

    if isinstance(data, dict):
        for value in data.values():
            if isinstance(value, list) and value and all(isinstance(x, dict) for x in value):
                return pd.DataFrame(value)
        return pd.DataFrame([data])

    return None

def parse_markdown_table_to_df(text: str):
    if not text or "|" not in text:
        return None

    lines = [line.strip() for line in text.splitlines() if "|" in line]
    if len(lines) < 2:
        return None

    header_idx = None
    for i in range(len(lines) - 1):
        if re.fullmatch(r"\|?[\s:-|]+\|?", lines[i + 1]):
            header_idx = i
            break

    if header_idx is None:
        return None

    header_line = lines[header_idx]
    data_lines = lines[header_idx + 2:]

    headers = [h.strip() for h in header_line.strip("|").split("|")]
    rows = []

    for line in data_lines:
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) == len(headers):
            rows.append(cells)

    if not rows:
        return None

    return pd.DataFrame(rows, columns=headers)

def try_build_result_dataframe(full_text: str):
    data = extract_json_block(full_text)
    if data is not None:
        df = json_to_dataframe(data)
        if df is not None and not df.empty:
            return df

    df = parse_markdown_table_to_df(full_text)
    if df is not None and not df.empty:
        return df

    return None

# ---------------------------------
# HTML/CSS/JS 코드 추출 + 미리보기
# ---------------------------------
def extract_code_blocks(text: str):
    result = {
        "html": "",
        "css": "",
        "js": ""
    }

    if not text:
        return result

    matches = re.findall(r"```(\w+)?\s*(.*?)```", text, re.DOTALL)
    for lang, code in matches:
        lang = (lang or "").strip().lower()
        code = code.strip()

        if lang in ["html", "htm"]:
            result["html"] += "\n" + code
        elif lang == "css":
            result["css"] += "\n" + code
        elif lang in ["js", "javascript"]:
            result["js"] += "\n" + code

    return result

def build_preview_html_from_response(text: str):
    blocks = extract_code_blocks(text)

    html_code = blocks["html"].strip()
    css_code = blocks["css"].strip()
    js_code = blocks["js"].strip()

    if not html_code and not css_code and not js_code:
        return None, blocks

    if not html_code:
        return None, blocks

    if "<html" in html_code.lower():
        final_html = html_code

        if css_code:
            if "</head>" in final_html.lower():
                final_html = re.sub(
                    r"</head>",
                    f"<style>\n{css_code}\n</style>\n</head>",
                    final_html,
                    flags=re.IGNORECASE
                )
            else:
                final_html = f"<style>\n{css_code}\n</style>\n" + final_html

        if js_code:
            if "</body>" in final_html.lower():
                final_html = re.sub(
                    r"</body>",
                    f"<script>\n{js_code}\n</script>\n</body>",
                    final_html,
                    flags=re.IGNORECASE
                )
            else:
                final_html += f"\n<script>\n{js_code}\n</script>\n"

        return final_html, blocks

    final_html = f"""
<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<style>
body {{
    font-family: Arial, sans-serif;
    padding: 20px;
    margin: 0;
    background: #ffffff;
}}
{css_code}
</style>
</head>
<body>
{html_code}
<script>
{js_code}
</script>
</body>
</html>
"""
    return final_html, blocks

def should_show_preview(user_input: str, response_text: str) -> bool:
    combined = f"{user_input}\n{response_text}".lower()

    keywords = [
        "html", "css", "js", "javascript",
        "퍼블리싱", "마크업", "웹페이지", "랜딩페이지",
        "코드", "미리보기", "화면 만들어", "ui 만들어"
    ]

    has_keyword = any(k in combined for k in keywords)
    has_html_block = "```html" in response_text.lower()

    return has_keyword or has_html_block

def should_prioritize_code_preview(query: str, files) -> bool:
    q = str(query).lower()
    code_keywords = [
        "html", "css", "js", "javascript",
        "시안", "퍼블리싱", "마크업", "웹페이지", "랜딩페이지",
        "코드", "화면", "ui", "ux"
    ]
    has_code_intent = any(k in q for k in code_keywords)

    has_image_attachment = False
    for f in files or []:
        name = str(getattr(f, "name", "")).lower()
        mime = str(getattr(f, "type", "")).lower()
        if name.endswith((".png", ".jpg", ".jpeg", ".webp", ".gif")) or mime.startswith("image/"):
            has_image_attachment = True
            break

    return has_code_intent and has_image_attachment

DESIGN_PREVIEW_INSTRUCTION = """
[출력 지시 — 시안 보여주기 모드]
사용자는 코드를 읽으려는 게 아니라 화면 시안을 '보려는' 것이다. 앱이 HTML을 브라우저 미리보기로 렌더한다.
- CSS/JS를 모두 포함한 완성된 HTML 문서 하나를 ```html 코드블록 하나로만 제공한다.
- 코드 설명, 사용 방법, 코드 복사 안내는 쓰지 않는다.
- 코드블록 밖에는 시안의 구성과 디자인 의도를 2~4줄로만 요약한다.
- 파일을 만들었다거나 다운로드할 수 있다고 말하지 않는다.
"""

def strip_code_blocks_for_display(text: str) -> str:
    """시안 모드에서 채팅에 코드 대신 안내문을 보여주기 위해 코드블록을 제거."""
    if not text:
        return ""
    shown = re.sub(r"```[\w-]*\s*.*?```", "", text, flags=re.DOTALL)
    if "```" in shown:  # 스트리밍 중 아직 닫히지 않은 코드블록
        shown = shown[:shown.index("```")] + "\n\n_🛠 시안을 그리는 중..._"
    shown = re.sub(r"\n{3,}", "\n\n", shown).strip()
    return shown or "시안을 미리보기로 띄웠어요."

def find_latest_design_html(messages: list):
    """대화에서 가장 최근 시안 HTML을 찾는다 (저장된 preview_html 우선, 없으면 코드블록에서 생성)."""
    for msg in reversed(messages or []):
        if msg.get("role") != "assistant":
            continue
        if msg.get("preview_html"):
            return msg["preview_html"]
        content = str(msg.get("content", ""))
        if "```html" in content.lower():
            html_doc, _ = build_preview_html_from_response(content)
            if html_doc:
                return html_doc
    return None

def message_content_for_model(msg: dict) -> str:
    """모델에 보낼 히스토리 내용. 시안 메시지는 화면에서 숨긴 HTML을 다시 붙여 수정 요청에 대응."""
    content = msg.get("content", "")
    if msg.get("preview_html") and isinstance(content, str):
        content += f"\n\n[이 답변에서 보여준 시안 HTML]\n```html\n{msg['preview_html']}\n```"
    return content

def html_to_pdf_bytes(html_doc: str) -> tuple:
    """HTML을 실제 PDF 파일 바이트로 변환. (pdf_bytes | None, 실패 사유) 반환.
    설치된 엔진(weasyprint → playwright)을 순서대로 시도한다."""
    errors = []

    def _valid(data):
        return isinstance(data, (bytes, bytearray)) and len(data) > 100 and bytes(data[:5]) == b"%PDF-"

    try:
        from weasyprint import HTML as WeasyHTML
        pdf = WeasyHTML(string=html_doc).write_pdf()
        if _valid(pdf):
            return bytes(pdf), ""
        errors.append("weasyprint: 유효한 PDF가 생성되지 않음")
    except ImportError:
        errors.append("weasyprint 미설치")
    except Exception as e:
        errors.append(f"weasyprint 오류: {e}")

    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch()
            try:
                page = browser.new_page()
                page.set_content(html_doc, wait_until="networkidle", timeout=15000)
                pdf = page.pdf(format="A4", print_background=True)
            finally:
                browser.close()
        if _valid(pdf):
            return bytes(pdf), ""
        errors.append("playwright: 유효한 PDF가 생성되지 않음")
    except ImportError:
        errors.append("playwright 미설치")
    except Exception as e:
        errors.append(f"playwright 오류: {e}")

    return None, " / ".join(errors)

def _design_signature(html_doc: str) -> str:
    return hashlib.sha1(html_doc.encode("utf-8")).hexdigest()

def build_preview_pdf(html_doc: str):
    """PDF 생성 결과를 세션에 저장 (버튼 on_click 콜백으로도 사용)."""
    pdf, error = html_to_pdf_bytes(html_doc)
    st.session_state.preview_pdf = {"sig": _design_signature(html_doc), "bytes": pdf, "error": error}

def show_design_preview(html_doc: str):
    """이전 대화의 시안을 다시 띄우는 콜백."""
    st.session_state.last_preview_html = html_doc
    st.session_state.last_preview_blocks = {"html": "", "css": "", "js": ""}
    st.session_state.last_preview_mode = "preview"

def render_browser_preview(html_doc: str, height: int = 720):
    """실제 브라우저처럼 렌더되는 미리보기 (데스크톱/모바일 폭 전환, 새 탭 열기, 인쇄)."""
    payload = json.dumps(html_doc).replace("</", "<\\/")
    components.html(
        f"""
<style>
  body {{ margin:0; font-family: Inter, -apple-system, 'Malgun Gothic', sans-serif; }}
  .bar {{ display:flex; gap:6px; align-items:center; padding:8px 10px; background:#f3efe8;
          border:1px solid #ddd6cc; border-bottom:none; border-radius:10px 10px 0 0; }}
  .bar button {{ border:1px solid #cfc6b8; background:#fff; border-radius:6px; padding:4px 10px;
                 font-size:13px; cursor:pointer; }}
  .bar button.on {{ background:#5b4636; color:#fff; border-color:#5b4636; }}
  .bar .sp {{ flex:1; }}
  .stage {{ height:{height}px; background:#e9e4dc; border:1px solid #ddd6cc; border-radius:0 0 10px 10px;
            display:flex; justify-content:center; overflow:auto; }}
  iframe {{ width:100%; height:100%; border:0; background:#fff; transition:width .2s; }}
</style>
<div class="bar">
  <button id="bd" class="on" onclick="setW('100%', this)">🖥 데스크톱</button>
  <button id="bt" onclick="setW('768px', this)">📟 태블릿</button>
  <button id="bm" onclick="setW('390px', this)">📱 모바일</button>
  <span class="sp"></span>
  <button onclick="openTab()">↗ 새 탭에서 열기</button>
  <button onclick="printIt()">🖨 인쇄</button>
</div>
<div class="stage"><iframe id="pv" title="시안 미리보기"></iframe></div>
<script>
  const DOC = {payload};
  const f = document.getElementById('pv');
  f.srcdoc = DOC;
  function setW(w, btn) {{
    f.style.width = w;
    document.querySelectorAll('.bar button.on').forEach(b => b.classList.remove('on'));
    btn.classList.add('on');
  }}
  function openTab() {{
    const url = URL.createObjectURL(new Blob([DOC], {{type: 'text/html'}}));
    const w = window.open(url, '_blank');
    if (!w) alert('팝업이 차단되었습니다. 브라우저에서 팝업을 허용해 주세요.');
  }}
  function printIt() {{
    try {{ f.contentWindow.focus(); f.contentWindow.print(); }} catch (e) {{ openTab(); }}
  }}
</script>
""",
        height=height + 52,
        scrolling=False,
    )

def _render_code_blocks(preview_html: str, preview_blocks: dict):
    shown = False
    for lang, label in (("html", "HTML"), ("css", "CSS"), ("js", "JavaScript")):
        code = (preview_blocks or {}).get(lang, "").strip()
        if code:
            st.markdown(f"**{label}**")
            st.code(code, language="javascript" if lang == "js" else lang)
            shown = True
    if not shown:
        st.code(preview_html, language="html")

def _render_pdf_section(preview_html: str, key_prefix: str):
    """PDF 다운로드 버튼은 실제 PDF 파일이 만들어진 경우에만 표시한다."""
    state = st.session_state.get("preview_pdf")
    if state and state.get("sig") == _design_signature(preview_html):
        if state.get("bytes"):
            st.download_button(
                label="📄 PDF 다운로드",
                data=state["bytes"],
                file_name="design_preview.pdf",
                mime="application/pdf",
                key=f"{key_prefix}_download_pdf",
                use_container_width=True,
            )
        else:
            st.warning(
                "PDF 파일을 만들지 못했습니다. 미리보기의 🖨 인쇄 → 'PDF로 저장'을 이용해 주세요.\n\n"
                f"사유: {state.get('error') or '알 수 없음'}"
            )
        return

    st.button(
        "📄 PDF 파일 만들기",
        key=f"{key_prefix}_make_pdf",
        on_click=build_preview_pdf,
        args=(preview_html,),
        use_container_width=True,
    )

def render_preview_panel(preview_html: str, preview_blocks: dict, key_prefix: str, mode: str = "code"):
    """mode="preview": 시안 보여주기 (브라우저 미리보기 중심, 코드는 접어둠)
       mode="code"   : 코드 제공 (코드는 답변 본문에 있고, 미리보기는 접어둠)"""
    if mode == "preview":
        st.subheader("🖥 시안 미리보기")
        render_browser_preview(preview_html)
    else:
        st.subheader("💻 코드 결과")
        with st.expander("🖥 브라우저 미리보기", expanded=False):
            render_browser_preview(preview_html, height=600)

    col_html, col_pdf = st.columns(2)
    with col_html:
        st.download_button(
            label="📥 HTML 파일 다운로드",
            data=preview_html,
            file_name="preview.html",
            mime="text/html",
            key=f"{key_prefix}_download_html",
            use_container_width=True,
        )
    with col_pdf:
        _render_pdf_section(preview_html, key_prefix)

    if mode == "preview":
        with st.expander("코드 보기", expanded=False):
            _render_code_blocks(preview_html, preview_blocks)

# ---------------------------------
# 검색 유틸
# ---------------------------------
def safe_link(url: str) -> str:
    if not url:
        return ""
    return html.escape(url, quote=True)

def clean_html_text(text: str) -> str:
    if not text:
        return ""
    text = re.sub(r"<[^>]+>", "", text)
    return html.unescape(text).strip()

def should_search_web(query: str) -> bool:
    keywords = [
        "최신", "최근", "오늘", "뉴스", "이슈", "발표", "동향",
        "맛집", "카페", "식당", "술집", "브런치", "디저트",
        "근처", "어디", "추천", "여행", "여행지", "가볼만한 곳",
        "가격", "얼마", "출시", "일정", "오픈", "영업시간",
        "주가", "환율", "날씨", "후기", "리뷰", "순위",
        "뭐야", "왜", "어떻게", "정보", "찾아줘", "검색", "알려줘",
        "비교", "베스트", "인기", "사진", "이미지"
    ]
    return any(k in query for k in keywords)

def build_search_plan(query: str) -> dict:
    q = query.lower()

    local_keywords = [
        "맛집", "식당", "카페", "술집", "브런치", "디저트",
        "여행지", "가볼만한 곳", "데이트", "근처", "장소", "어디",
        "관광지", "볼거리", "놀거리", "숙소", "호텔"
    ]
    recency_keywords = [
        "뉴스", "최근", "최신", "오늘", "속보", "발표", "이슈",
        "논란", "동향", "주가", "환율", "날씨", "시세", "전망",
        "왜 떨어져", "왜 올랐", "무슨 일", "업데이트", "출시"
    ]
    image_keywords = [
        "사진", "이미지", "인테리어", "분위기", "외관", "메뉴", "비주얼"
    ]

    use_local = any(k in q for k in local_keywords)
    use_openai_web = any(k in q for k in recency_keywords)
    wants_images = any(k in q for k in image_keywords) or use_local

    use_naver_news = use_openai_web or "리뷰" in q or "후기" in q
    use_naver_web = use_local or use_openai_web or "추천" in q or "비교" in q

    mode_labels = []
    if use_local:
        mode_labels.append("네이버 로컬")
    if use_naver_news:
        mode_labels.append("네이버 뉴스")
    if use_naver_web:
        mode_labels.append("네이버 웹")
    if use_openai_web:
        mode_labels.append("OpenAI 웹검색")
    if wants_images:
        mode_labels.append("네이버 이미지")

    return {
        "use_local": use_local,
        "use_naver_news": use_naver_news,
        "use_naver_web": use_naver_web,
        "use_openai_web": use_openai_web,
        "wants_images": wants_images,
        "mode_labels": mode_labels or ["일반 응답"]
    }

def make_image_search_query(query: str) -> str:
    q = query.strip()
    if any(keyword in q for keyword in ["맛집", "식당", "카페", "브런치", "디저트"]):
        return f"{q} 분위기 메뉴"
    if any(keyword in q for keyword in ["여행", "여행지", "관광지", "호텔", "숙소"]):
        return f"{q} 사진"
    return q

def should_generate_image(query: str) -> bool:
    q = query.lower().strip()
    image_keywords = [
        "이미지", "사진", "그림", "일러스트", "포스터", "캐릭터", "배너", "썸네일", "로고",
        "메뉴", "메뉴판", "홍보물", "전단", "브로슈어", "쿠폰"
    ]
    action_keywords = ["만들어줘", "만들어 줘", "생성", "제작", "만들기", "뽑아줘"]
    direct_draw_keywords = [
        "그려줘", "그려 줘", "그림 그려", "일러스트", "포스터", "렌더링", "스케치",
        "디자인해줘", "디자인 해줘", "시안"
    ]
    return any(k in q for k in direct_draw_keywords) or (
        any(k in q for k in image_keywords) and any(k in q for k in action_keywords)
    )

def extract_image_generation_prompt(query: str) -> str:
    prompt = query.strip()
    cleanup_tokens = [
        "이미지 만들어줘", "이미지 생성해줘", "이미지 생성", "사진 만들어줘", "그림 그려줘",
        "그림 만들어줘", "일러스트 만들어줘", "포스터 만들어줘", "이미지로 만들어줘",
        "사진으로 만들어줘", "그려 줘", "그려줘"
    ]
    for token in cleanup_tokens:
        prompt = prompt.replace(token, "").strip()
    return prompt or query.strip()

def detect_image_generation_mode(query: str) -> str:
    q = str(query).lower()
    is_cafe = any(k in q for k in ["카페", "커피", "음료", "디저트"])
    wants_menu = any(k in q for k in ["메뉴", "메뉴판", "가격표"])
    wants_poster = any(k in q for k in ["포스터", "홍보", "신메뉴", "프로모션", "광고"])

    if is_cafe and wants_menu:
        return "cafe_menu"
    if is_cafe and wants_poster:
        return "cafe_poster"
    return "general"

def build_image_generation_spec(user_query: str, base_prompt: str, mode: str = None) -> dict:
    mode = mode or detect_image_generation_mode(user_query)
    if mode == "cafe_menu":
        enhanced_prompt = (
            f"{base_prompt}\n\n"
            "카페 메뉴판 디자인 스타일로 생성. 한국어 텍스트가 자연스럽고 읽기 쉬워야 함. "
            "섹션 구분(예: COFFEE / NON-COFFEE / TEA / ADE / DESSERT), 가격은 숫자로 선명하게 표기. "
            "배경 대비를 높여 가독성 우선, 메뉴명 정렬 깔끔하게. 군더더기 없는 상업용 메뉴판 톤."
        )
        return {"mode": mode, "prompt": enhanced_prompt, "size": "1536x1024", "quality": "high"}

    if mode == "cafe_poster":
        enhanced_prompt = (
            f"{base_prompt}\n\n"
            "카페 신메뉴 홍보 포스터 스타일로 생성. 세로형 레이아웃, 중앙 제품 히어로샷, "
            "상단에 임팩트 있는 헤드라인, 하단에 짧은 카피와 브랜드 무드. "
            "컬러는 청량하고 트렌디한 톤, 상업 광고물처럼 완성도 높게."
        )
        return {"mode": mode, "prompt": enhanced_prompt, "size": "1024x1536", "quality": "high"}

    return {"mode": mode, "prompt": base_prompt, "size": "1024x1024", "quality": "medium"}

# ---------------------------------
# LLM 기반 요청 라우팅
# ---------------------------------
ROUTER_MODEL = "gpt-4o-mini"
ROUTER_HISTORY_TURNS = 4
ROUTER_HISTORY_CHARS = 300

ROUTER_SYSTEM_PROMPT = """\
너는 AI 어시스턴트 앞단의 요청 분류기다. 사용자의 마지막 메시지(와 직전 대화 맥락)를 보고 어떻게 처리할지 결정한다.

[intent]
- "image_generation": 사용자가 새 이미지(그림, 일러스트, 포스터, 로고, 배너, 메뉴판 이미지 등)를 '만들어/그려' 달라는 경우만.
  · 이미지를 '찾아/보여' 달라는 요청은 image_generation이 아니다(검색).
  · 첨부 이미지를 보고 HTML/CSS/코드/화면을 만들어 달라는 요청은 "chat"이다.
  · 이미지 설명·분석·OCR 요청도 "chat"이다.
- "chat": 그 외 전부.

[needs_search] — 모델 내부 지식만으로 정확히 답하기 어려운 경우에만 true.
- true: 최신 뉴스/이슈, 주가·환율·날씨·시세, 특정 장소·맛집·여행지 추천, 최근 출시·일정·가격, 실제 후기/리뷰, 특정 실존 업체·제품의 현재 정보.
- false: 일반 지식, 개념 설명, 코딩, 번역, 요약, 글쓰기, 첨부 파일/문서 분석, 업무 문서 작성, 잡담.
  "왜", "어떻게", "알려줘" 같은 표현만으로 검색이 필요하다고 판단하지 마라.

[검색 소스] needs_search가 false면 모두 false.
- use_local: 장소/맛집/카페/숙소/관광지 등 위치 기반 정보.
- use_naver_news: 국내 뉴스, 이슈, 여론, 리뷰/후기.
- use_naver_web: 국내 블로그/웹문서가 도움이 되는 일반 정보, 추천, 비교.
- use_openai_web: 최신성이 중요한 정보(뉴스, 시세, 발표, 출시, 해외 정보).
- wants_images: 장소 분위기/메뉴/외관 등 사진이 답변에 도움이 될 때, 또는 사진을 보여 달라고 할 때.

[search_query] 검색엔진에 넣을 짧은 한국어 키워드(대화 맥락의 대명사를 실제 대상으로 치환). 검색이 없으면 "".
[image_search_query] 이미지 검색용 키워드. wants_images가 false면 "".

[image_prompt] intent가 image_generation일 때, 생성할 이미지를 구체적으로 묘사한 프롬프트("만들어줘" 같은 요청 표현 제거). 아니면 "".
[image_mode] image_generation일 때: 카페 메뉴판이면 "cafe_menu", 카페/음료 홍보 포스터면 "cafe_poster", 그 외 "general". 아니면 "general".

[design_output] 웹/앱 화면(HTML/CSS/JS) 관련 요청의 출력 방식. '코드 제공'과 '시안 보여주기'를 구분한다.
- "code": 코드 자체를 원함. 예) "HTML 코드 줘", "마크업 짜줘", "소스 보여줘", "CSS 코드로 줘", "코드 복사할래".
- "preview": 화면을 눈으로 보고 싶어 함. 예) "시안 보여줘", "화면 보여줘", "미리보기", "어떻게 보이는지 보여줘",
  "랜딩페이지 시안 만들어줘", "버튼 파랗게 바꿔서 보여줘".
- "none": 웹 화면/코드와 무관.
- 웹/앱 화면 시안은 intent를 image_generation이 아니라 "chat"으로 둔다. (포스터·로고·일러스트 같은 그림은 image_generation)

[reuse_last_design] design_output이 "preview"이고, 수정·새 작성 요청 없이 이미 만든 시안을 다시 보여 달라는 경우만 true.
  예) "시안 보여줘", "아까 그 화면 보여줘", "미리보기 띄워줘" → true / "색 바꿔서 보여줘", "새로 만들어 보여줘" → false

[wants_pdf] 결과를 PDF 파일로 받고 싶다고 하면 true.
"""

ROUTER_SCHEMA = {
    "type": "object",
    "properties": {
        "intent": {"type": "string", "enum": ["chat", "image_generation"]},
        "needs_search": {"type": "boolean"},
        "use_local": {"type": "boolean"},
        "use_naver_news": {"type": "boolean"},
        "use_naver_web": {"type": "boolean"},
        "use_openai_web": {"type": "boolean"},
        "wants_images": {"type": "boolean"},
        "search_query": {"type": "string"},
        "image_search_query": {"type": "string"},
        "image_prompt": {"type": "string"},
        "image_mode": {"type": "string", "enum": ["general", "cafe_menu", "cafe_poster"]},
        "design_output": {"type": "string", "enum": ["none", "code", "preview"]},
        "reuse_last_design": {"type": "boolean"},
        "wants_pdf": {"type": "boolean"},
    },
    "required": [
        "intent", "needs_search", "use_local", "use_naver_news", "use_naver_web",
        "use_openai_web", "wants_images", "search_query", "image_search_query",
        "image_prompt", "image_mode", "design_output", "reuse_last_design", "wants_pdf",
    ],
    "additionalProperties": False,
}

SEARCH_SOURCE_LABELS = [
    ("use_local", "네이버 로컬"),
    ("use_naver_news", "네이버 뉴스"),
    ("use_naver_web", "네이버 웹"),
    ("use_openai_web", "OpenAI 웹검색"),
    ("wants_images", "네이버 이미지"),
]

def _search_mode_labels(plan: dict) -> list:
    return [label for key, label in SEARCH_SOURCE_LABELS if plan.get(key)] or ["일반 응답"]

def _format_router_history(history: list) -> str:
    lines = []
    for msg in (history or [])[-ROUTER_HISTORY_TURNS:]:
        content = msg.get("content", "")
        if isinstance(content, list):
            content = " ".join(
                str(part.get("text", "")) for part in content if isinstance(part, dict)
            )
        content = str(content).strip().replace("\n", " ")
        if len(content) > ROUTER_HISTORY_CHARS:
            content = content[:ROUTER_HISTORY_CHARS] + "…"
        if content:
            lines.append(f"{msg.get('role', 'user')}: {content}")
    return "\n".join(lines)

def _keyword_design_output(query: str) -> tuple[str, bool]:
    """키워드 기반 (design_output, reuse_last_design) 추정 — 라우터 폴백용."""
    q = str(query).lower()
    code_kw = ["코드", "html", "css", "javascript", "마크업", "소스", "퍼블리싱"]
    preview_kw = ["시안", "미리보기", "화면 보여", "보여줘", "보여 줘"]
    change_kw = ["바꿔", "수정", "변경", "만들어", "추가", "새로", "다시 만들"]
    if any(k in q for k in preview_kw) and not any(k in q for k in ["코드", "소스"]):
        return "preview", not any(k in q for k in change_kw)
    if any(k in q for k in code_kw):
        return "code", False
    return "none", False

def _keyword_route(query: str) -> dict:
    """LLM 라우터 실패 시 사용하는 기존 키워드 기반 분류."""
    plan = build_search_plan(query)
    design_output, reuse_last_design = _keyword_design_output(query)
    is_image_gen = is_image_generation_request(query)
    if design_output != "none" and not any(k in query for k in ["포스터", "로고", "일러스트", "그림", "캐릭터"]):
        is_image_gen = False
    return {
        "intent": "image_generation" if is_image_gen else "chat",
        "needs_search": should_search_web(query),
        "use_local": plan["use_local"],
        "use_naver_news": plan["use_naver_news"],
        "use_naver_web": plan["use_naver_web"],
        "use_openai_web": plan["use_openai_web"],
        "wants_images": plan["wants_images"],
        "search_query": query,
        "image_search_query": make_image_search_query(query),
        "image_prompt": get_image_generation_prompt(query) if is_image_gen else "",
        "image_mode": detect_image_generation_mode(query),
        "design_output": design_output,
        "reuse_last_design": reuse_last_design,
        "wants_pdf": "pdf" in query.lower(),
        "source": "keyword",
    }

def route_request(query: str, history: list = None, has_image_attachment: bool = False) -> dict:
    """사용자 요청을 LLM으로 분류해 이미지 생성 여부와 검색 계획을 결정한다."""
    context = _format_router_history(history)
    router_input = (
        f"[직전 대화]\n{context or '(없음)'}\n\n"
        f"[이미지 첨부 여부] {'있음' if has_image_attachment else '없음'}\n\n"
        f"[사용자 마지막 메시지]\n{query}"
    )
    try:
        resp = client.responses.create(
            model=ROUTER_MODEL,
            instructions=ROUTER_SYSTEM_PROMPT,
            input=router_input,
            text={
                "format": {
                    "type": "json_schema",
                    "name": "request_route",
                    "schema": ROUTER_SCHEMA,
                    "strict": True,
                }
            },
            temperature=0,
            max_output_tokens=400,
        )
        route = json.loads(resp.output_text)
        route["source"] = "llm"
    except Exception as e:
        print(f"[router] LLM 분류 실패, 키워드 분류로 대체: {e}")
        return _keyword_route(query)

    if not route.get("needs_search"):
        for key, _ in SEARCH_SOURCE_LABELS:
            route[key] = False
    route["search_query"] = (route.get("search_query") or "").strip() or query
    route["image_search_query"] = (route.get("image_search_query") or "").strip() or route["search_query"]
    route["image_prompt"] = (route.get("image_prompt") or "").strip() or query
    if route.get("design_output") != "preview":
        route["reuse_last_design"] = False
    return route

def build_search_plan_from_route(route: dict, force_search: bool = False) -> dict:
    plan = {key: bool(route.get(key)) for key, _ in SEARCH_SOURCE_LABELS}
    if force_search and not any(plan.values()):
        # '항상 검색' 모드인데 라우터가 검색 불필요로 판단한 경우 기본 웹문서 검색
        plan["use_naver_web"] = True
    plan["search_query"] = route.get("search_query", "")
    plan["image_search_query"] = route.get("image_search_query", "")
    plan["mode_labels"] = _search_mode_labels(plan)
    return plan

# ---------------------------------
# 네이버 검색
# ---------------------------------
def naver_search(query: str, search_type: str = "local", display: int = 5):
    if not NAVER_CLIENT_ID or not NAVER_CLIENT_SECRET:
        return [{"error": "NAVER_CLIENT_ID / NAVER_CLIENT_SECRET 이 설정되지 않았습니다."}]

    url_map = {
        "webkr": "https://openapi.naver.com/v1/search/webkr.json",
        "news": "https://openapi.naver.com/v1/search/news.json",
        "blog": "https://openapi.naver.com/v1/search/blog.json",
        "local": "https://openapi.naver.com/v1/search/local.json",
    }

    url = url_map.get(search_type, url_map["local"])
    headers = {
        "X-Naver-Client-Id": NAVER_CLIENT_ID,
        "X-Naver-Client-Secret": NAVER_CLIENT_SECRET,
    }
    params = {
        "query": query,
        "display": display,
        "start": 1,
    }

    if search_type == "local":
        params["sort"] = "random"

    try:
        res = requests.get(url, headers=headers, params=params, timeout=15)
        res.raise_for_status()
        data = res.json()
        items = data.get("items", [])

        results = []
        for item in items:
            results.append({
                "title": clean_html_text(item.get("title", "")),
                "description": clean_html_text(item.get("description", "")),
                "link": item.get("link", ""),
                "originallink": item.get("originallink", ""),
                "roadAddress": item.get("roadAddress", ""),
                "address": item.get("address", ""),
                "category": item.get("category", ""),
                "telephone": item.get("telephone", ""),
            })

        if not results:
            return [{"error": "검색 결과가 없습니다."}]
        return results

    except Exception as e:
        return [{"error": f"네이버 검색 오류: {e}"}]

def naver_image_search(query: str, display: int = 6):
    if not NAVER_CLIENT_ID or not NAVER_CLIENT_SECRET:
        return [{"error": "NAVER_CLIENT_ID / NAVER_CLIENT_SECRET 이 설정되지 않았습니다."}]

    url = "https://openapi.naver.com/v1/search/image.json"
    headers = {
        "X-Naver-Client-Id": NAVER_CLIENT_ID,
        "X-Naver-Client-Secret": NAVER_CLIENT_SECRET,
    }
    params = {
        "query": query,
        "display": display,
        "start": 1,
        "sort": "sim"
    }

    try:
        res = requests.get(url, headers=headers, params=params, timeout=15)
        res.raise_for_status()
        data = res.json()
        items = data.get("items", [])

        results = []
        for item in items:
            results.append({
                "title": clean_html_text(item.get("title", "")),
                "link": item.get("link", ""),
                "thumbnail": item.get("thumbnail", ""),
                "sizeheight": item.get("sizeheight", ""),
                "sizewidth": item.get("sizewidth", "")
            })

        if not results:
            return [{"error": "이미지 검색 결과가 없습니다."}]
        return results

    except Exception as e:
        return [{"error": f"네이버 이미지 검색 오류: {e}"}]

def get_valid_image_results(image_results):
    return [
        item for item in (image_results or [])
        if "error" not in item and item.get("thumbnail")
    ]

def format_image_search_results(image_results) -> str:
    valid_items = get_valid_image_results(image_results)
    if not valid_items:
        return "이미지 검색 결과 없음"

    lines = []
    for i, item in enumerate(valid_items, start=1):
        lines.append(
            f"{i}. 제목: {item.get('title', '')}\n"
            f"   썸네일: {item.get('thumbnail', '')}\n"
            f"   원본 링크: {item.get('link', '')}"
        )
    return "\n\n".join(lines)

def generate_openai_image(prompt: str, size: str = "1024x1024", quality: str = "medium"):
    response = client.images.generate(
        model="gpt-image-1",
        prompt=prompt,
        size=size,
        quality=quality,
    )

    data = _to_dict(response).get("data", [])
    images = []
    for idx, item in enumerate(data, start=1):
        b64 = item.get("b64_json")
        image_url = item.get("url")
        image_bytes = None
        display_url = image_url

        if b64:
            image_bytes = base64.b64decode(b64)
            display_url = f"data:image/png;base64,{b64}"

        images.append({
            "id": idx,
            "prompt": prompt,
            "image_url": display_url,
            "image_bytes": image_bytes,
            "mime_type": "image/png"
        })

    return images

def format_search_summary(search_plan: dict, naver_results: dict, openai_web_sources: list) -> str:
    badges = "".join(
        f'<span class="search-badge">{html.escape(label)}</span>'
        for label in search_plan.get("mode_labels", [])
    )
    local_count = len([x for x in naver_results.get("local", []) if "error" not in x])
    news_count = len([x for x in naver_results.get("news", []) if "error" not in x])
    web_count = len([x for x in naver_results.get("web", []) if "error" not in x])
    image_count = len(get_valid_image_results(naver_results.get("image", [])))
    source_count = len(openai_web_sources)

    lines = [
        f"<div class='search-summary'><div><strong>검색 보강 모드</strong></div><div style='margin-top:8px'>{badges}</div>",
        f"<div style='margin-top:10px; color:#475569; font-size:0.92rem;'>네이버 로컬 {local_count}건 · 뉴스 {news_count}건 · 웹 {web_count}건 · 이미지 {image_count}건 · OpenAI 출처 {source_count}건</div></div>"
    ]
    return "".join(lines)

def format_naver_search_results(results, search_type="local") -> str:
    if not results:
        return "검색 결과 없음"

    lines = []
    for i, item in enumerate(results, start=1):
        if "error" in item:
            lines.append(f"{i}. 오류: {item['error']}")
            continue

        if search_type == "local":
            lines.append(
                f"{i}. 제목: {item.get('title','')}\n"
                f"   카테고리: {item.get('category','')}\n"
                f"   주소: {item.get('roadAddress') or item.get('address','')}\n"
                f"   전화: {item.get('telephone','')}\n"
                f"   링크: {item.get('link','')}"
            )
        else:
            lines.append(
                f"{i}. 제목: {item.get('title','')}\n"
                f"   요약: {item.get('description','')}\n"
                f"   링크: {item.get('originallink') or item.get('link','')}"
            )

    return "\n\n".join(lines)

def render_naver_search_results(results, search_type="local"):
    if not results:
        st.info("검색 결과가 없습니다.")
        return

    for i, item in enumerate(results, start=1):
        if "error" in item:
            st.warning(item["error"])
            continue

        if search_type == "local":
            link = safe_link(item.get("link", ""))
            telephone = html.escape(item.get("telephone", "") or "정보 없음")
            address = html.escape(item.get("roadAddress") or item.get("address", "") or "주소 정보 없음")
            category = html.escape(item.get("category", "") or "카테고리 없음")
            body = f"""
            <div class="result-card">
                <div class="result-title">{i}. {html.escape(item.get('title',''))}</div>
                <div class="result-meta">
                    <strong>카테고리</strong>: {category}<br>
                    <strong>주소</strong>: {address}<br>
                    <strong>전화</strong>: {telephone}<br>
                    {"<a href='" + link + "' target='_blank'>상세 링크 열기</a>" if link else ""}
                </div>
            </div>
            """
        else:
            raw_link = item.get("originallink") or item.get("link", "")
            link = safe_link(raw_link)
            description = html.escape(item.get("description", "") or "설명 없음")
            body = f"""
            <div class="result-card">
                <div class="result-title">{i}. {html.escape(item.get('title',''))}</div>
                <div class="result-meta">
                    요약: {description}<br>
                    {"<a href='" + link + "' target='_blank'>원문 열기</a>" if link else ""}
                </div>
            </div>
            """
        st.markdown(body, unsafe_allow_html=True)

def render_image_results(image_results):
    if not image_results:
        st.info("이미지 검색 결과가 없습니다.")
        return

    valid_items = get_valid_image_results(image_results)
    error_items = [item for item in image_results if "error" in item]

    for item in error_items:
        st.warning(item["error"])

    if not valid_items:
        return

    column_count = max(1, min(3, len(valid_items)))
    cols = st.columns(column_count)
    for idx, item in enumerate(valid_items):
        with cols[idx % len(cols)]:
            with st.container(border=True):
                _, center_col, _ = st.columns([1, 2, 1])
                with center_col:
                    st.image(item["thumbnail"], use_container_width=True)
                width = item.get("sizewidth") or "-"
                height = item.get("sizeheight") or "-"
                st.markdown(
                    f"""
                    <div class="image-card-meta">
                        <div class="image-card-title">{html.escape(item.get('title') or '이미지 결과')}</div>
                        <div class="image-card-sub">썸네일 크기: {html.escape(str(width))} × {html.escape(str(height))}</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                link = item.get("link", "")
                if link:
                    st.link_button("원본 보기", link, use_container_width=True)

def render_generated_images(generated_images):
    if not generated_images:
        return

    st.subheader("🎨 생성된 이미지")
    column_count = max(1, min(3, len(generated_images)))
    cols = st.columns(column_count)
    for idx, item in enumerate(generated_images):
        with cols[idx % len(cols)]:
            with st.container(border=True):
                _, center_col, _ = st.columns([1, 2, 1])
                with center_col:
                    st.image(item["image_url"], use_container_width=True)
                st.caption(item.get("prompt", "생성 이미지"))
                if item.get("image_bytes"):
                    st.download_button(
                        label=f"이미지 다운로드 {item['id']}",
                        data=item["image_bytes"],
                        file_name=f"generated_image_{item['id']}.png",
                        mime=item.get("mime_type", "image/png"),
                        key=f"download_generated_{item['id']}_{hash(item.get('prompt', ''))}"
                    )

# ---------------------------------
# OpenAI 웹검색
# ---------------------------------
def _to_dict(obj):
    if obj is None:
        return None
    if isinstance(obj, (str, int, float, bool)):
        return obj
    if isinstance(obj, list):
        return [_to_dict(x) for x in obj]
    if isinstance(obj, dict):
        return {k: _to_dict(v) for k, v in obj.items()}
    if hasattr(obj, "model_dump"):
        return _to_dict(obj.model_dump())
    if hasattr(obj, "dict"):
        return _to_dict(obj.dict())
    if hasattr(obj, "__dict__"):
        return _to_dict(vars(obj))
    return str(obj)

def extract_openai_web_sources(response) -> list:
    data = _to_dict(response)
    output_items = data.get("output", []) if isinstance(data, dict) else []

    sources = []
    seen = set()

    for item in output_items:
        if not isinstance(item, dict):
            continue
        if item.get("type") == "web_search_call":
            action = item.get("action", {}) or {}
            action_sources = action.get("sources", []) or []

            for src in action_sources:
                if not isinstance(src, dict):
                    continue
                url = src.get("url", "")
                src_type = src.get("type", "")
                if url and url not in seen:
                    seen.add(url)
                    sources.append({
                        "type": src_type,
                        "url": url
                    })

    return sources

def render_openai_web_sources(sources: list):
    if not sources:
        st.info("웹검색 출처가 없습니다.")
        return

    for i, src in enumerate(sources, start=1):
        url = src.get("url", "")
        src_type = src.get("type", "")

        st.markdown(
            f"""
            <div class="result-card">
                <div class="result-title">{i}. 출처</div>
                <div class="result-meta">
                    유형: {html.escape(src_type)}<br>
                    <a href="{html.escape(url, quote=True)}" target="_blank">링크 열기</a>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

def _extract_usage(response) -> tuple[int, int]:
    """(input_tokens, output_tokens) 반환. 없으면 (0, 0)."""
    try:
        usage = getattr(response, "usage", None)
        if usage is None:
            return 0, 0
        inp = getattr(usage, "input_tokens", 0) or 0
        out = getattr(usage, "output_tokens", 0) or 0
        return int(inp), int(out)
    except Exception:
        return 0, 0

def run_openai_web_search(model_name: str, instructions: str, history_for_model: list, user_content: list,
                          reasoning_effort: str = "medium"):
    common_kwargs = dict(
        **reasoning_kwargs(model_name, reasoning_effort),
        model=model_name,
        instructions=instructions,
        input=[
            *history_for_model,
            {"role": "user", "content": user_content}
        ],
        tool_choice="auto",
        include=["web_search_call.action.sources"]
    )

    try:
        response = client.responses.create(
            tools=[
                {
                    "type": "web_search",
                    "search_context_size": "medium"
                }
            ],
            **common_kwargs
        )
        return response.output_text, extract_openai_web_sources(response), _extract_usage(response)

    except Exception:
        response = client.responses.create(
            tools=[
                {
                    "type": "web_search_preview",
                    "search_context_size": "medium",
                    "search_content_types": ["text", "image"],
                    "user_location": {
                        "type": "approximate",
                        "city": "Seoul",
                        "country": "KR",
                        "region": "Seoul",
                        "timezone": "Asia/Seoul"
                    }
                }
            ],
            **common_kwargs
        )
        return response.output_text, extract_openai_web_sources(response), _extract_usage(response)

def is_image_generation_request(query: str) -> bool:
    matcher = globals().get("should_generate_image")
    if callable(matcher):
        return matcher(query)

    q = str(query).lower().strip()
    image_keywords = [
        "이미지", "사진", "그림", "일러스트", "포스터", "캐릭터", "배너", "썸네일", "로고",
        "메뉴", "메뉴판", "홍보물", "전단", "브로슈어", "쿠폰"
    ]
    action_keywords = ["만들어줘", "만들어 줘", "생성", "제작", "만들기", "뽑아줘"]
    direct_draw_keywords = [
        "그려줘", "그려 줘", "그림 그려", "일러스트", "포스터", "렌더링", "스케치",
        "디자인해줘", "디자인 해줘", "시안"
    ]
    return any(k in q for k in direct_draw_keywords) or (
        any(k in q for k in image_keywords) and any(k in q for k in action_keywords)
    )

def get_image_generation_prompt(query: str) -> str:
    extractor = globals().get("extract_image_generation_prompt")
    if callable(extractor):
        return extractor(query)
    return str(query).strip()

def get_default_runtime_state():
    return {
        "naver_results_map": {"local": [], "news": [], "web": [], "image": []},
        "openai_web_sources": [],
        "generated_images": [],
        "search_plan": {"mode_labels": ["일반 응답"]},
        "do_search": False,
    }

# ---------------------------------
# 대화 저장 함수 (MongoDB)
# ---------------------------------
ALL_PROJECTS = "__all__"

def get_default_chat_data():
    return {
        "title": "새 대화",
        "agent_role": "",
        "project_id": None,
        "messages": [],
    }

def create_new_chat(project_id: str = None):
    chat_id = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    username = st.session_state.get("username", "guest")
    data = get_default_chat_data()

    get_chats_col().insert_one({
        "username": username,
        "chat_id": chat_id,
        "project_id": project_id,
        "title": data["title"],
        "agent_role": data["agent_role"],
        "messages": data["messages"],
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    })
    return chat_id

def load_chat(chat_id: str):
    if not chat_id:
        return get_default_chat_data()

    username = st.session_state.get("username", "guest")
    doc = get_chats_col().find_one(
        {"username": username, "chat_id": chat_id},
        {"_id": 0, "title": 1, "agent_role": 1, "messages": 1, "project_id": 1}
    )

    if doc:
        return {
            "title": doc.get("title", "새 대화"),
            "agent_role": doc.get("agent_role", ""),
            "project_id": doc.get("project_id"),
            "messages": doc.get("messages", []),
        }

    return get_default_chat_data()

def append_message(chat_id: str, role: str, content: str, extra: dict = None):
    username = st.session_state.get("username", "guest")
    message_doc = {"role": role, "content": content, **(extra or {})}

    get_chats_col().update_one(
        {"username": username, "chat_id": chat_id},
        {
            "$push": {
                "messages": message_doc
            },
            "$set": {
                "updated_at": datetime.utcnow()
            },
            "$setOnInsert": {
                "created_at": datetime.utcnow(),
                "title": "새 대화"
            }
        },
        upsert=True
    )

def update_chat_title(chat_id: str, title: str):
    username = st.session_state.get("username", "guest")

    get_chats_col().update_one(
        {"username": username, "chat_id": chat_id},
        {
            "$set": {
                "title": title,
                "updated_at": datetime.utcnow()
            }
        }
    )

def update_chat_agent_role(chat_id: str, agent_role: str):
    username = st.session_state.get("username", "guest")
    get_chats_col().update_one(
        {"username": username, "chat_id": chat_id},
        {
            "$set": {
                "agent_role": agent_role.strip(),
                "updated_at": datetime.utcnow()
            }
        }
    )

def list_chats(project_id=ALL_PROJECTS, limit: int = 0):
    """대화 목록. project_id=None 이면 프로젝트 밖 대화만, ALL_PROJECTS 면 전체."""
    username = st.session_state.get("username", "guest")
    query = {"username": username}
    if project_id != ALL_PROJECTS:
        query["project_id"] = project_id  # None 은 필드가 없는 기존 대화도 포함

    cursor = (
        get_chats_col()
        .find(query, {"_id": 0, "chat_id": 1, "title": 1, "updated_at": 1, "project_id": 1})
        .sort("updated_at", -1)
    )
    if limit:
        cursor = cursor.limit(limit)

    return [
        {
            "id": doc["chat_id"],
            "title": doc.get("title", "제목 없음"),
            "project_id": doc.get("project_id"),
            "updated_at": doc.get("updated_at"),
        }
        for doc in cursor
    ]

def delete_chat(chat_id: str):
    username = st.session_state.get("username", "guest")
    get_chats_col().delete_one({"username": username, "chat_id": chat_id})

# ---------------------------------
# 프로젝트 / 메모리 (MongoDB)
# ---------------------------------
def list_projects() -> list:
    username = st.session_state.get("username", "guest")
    docs = get_projects_col().find({"username": username}, {"_id": 0}).sort("created_at", 1)
    return [
        {"id": d["project_id"], "name": d.get("name", "프로젝트"), "instructions": d.get("instructions", "")}
        for d in docs
    ]

def get_project(project_id: str):
    if not project_id:
        return None
    username = st.session_state.get("username", "guest")
    d = get_projects_col().find_one({"username": username, "project_id": project_id}, {"_id": 0})
    if not d:
        return None
    return {"id": d["project_id"], "name": d.get("name", "프로젝트"), "instructions": d.get("instructions", "")}

def create_project(name: str, instructions: str = "") -> str:
    username = st.session_state.get("username", "guest")
    project_id = "p_" + datetime.now().strftime("%Y%m%d%H%M%S%f")
    get_projects_col().insert_one({
        "username": username,
        "project_id": project_id,
        "name": name.strip()[:40],
        "instructions": instructions.strip(),
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    })
    return project_id

def update_project(project_id: str, name: str, instructions: str):
    username = st.session_state.get("username", "guest")
    get_projects_col().update_one(
        {"username": username, "project_id": project_id},
        {"$set": {"name": name.strip()[:40], "instructions": instructions.strip(), "updated_at": datetime.utcnow()}},
    )

def delete_project(project_id: str):
    """프로젝트 삭제. 소속 대화는 지우지 않고 '최근 대화'로 옮긴다."""
    username = st.session_state.get("username", "guest")
    get_chats_col().update_many(
        {"username": username, "project_id": project_id},
        {"$set": {"project_id": None}},
    )
    get_projects_col().delete_one({"username": username, "project_id": project_id})

def get_user_memory() -> str:
    username = st.session_state.get("username", "guest")
    doc = get_user_settings_col().find_one({"username": username}, {"_id": 0, "memory": 1})
    return (doc or {}).get("memory", "")

def set_user_memory(text: str):
    username = st.session_state.get("username", "guest")
    get_user_settings_col().update_one(
        {"username": username},
        {"$set": {"memory": text.strip(), "updated_at": datetime.utcnow()}},
        upsert=True,
    )

def get_usage_stats() -> dict:
    username = st.session_state.get("username", "guest")
    rows = list(get_chats_col().aggregate([
        {"$match": {"username": username}},
        {"$project": {"project_id": 1, "n": {"$size": {"$ifNull": ["$messages", []]}}}},
        {"$group": {"_id": "$project_id", "chats": {"$sum": 1}, "messages": {"$sum": "$n"}}},
    ]))
    return {
        "chats": sum(r["chats"] for r in rows),
        "messages": sum(r["messages"] for r in rows),
        "by_project": rows,
    }

def search_chats(keyword: str):
    """키워드로 대화 제목 및 메시지 내용을 검색한다."""
    username = st.session_state.get("username", "guest")
    if not keyword.strip():
        return []

    regex = {"$regex": keyword.strip(), "$options": "i"}
    docs = list(
        get_chats_col()
        .find(
            {
                "username": username,
                "$or": [
                    {"title": regex},
                    {"messages.content": regex},
                ]
            },
            {"_id": 0, "chat_id": 1, "title": 1, "updated_at": 1, "messages": 1}
        )
        .sort("updated_at", -1)
        .limit(30)
    )

    results = []
    for doc in docs:
        snippets = []
        kw_lower = keyword.strip().lower()
        for msg in doc.get("messages", []):
            content = msg.get("content", "")
            if kw_lower in content.lower():
                idx = content.lower().find(kw_lower)
                start = max(0, idx - 25)
                end = min(len(content), idx + len(keyword) + 60)
                snippet = ("…" if start > 0 else "") + content[start:end].replace("\n", " ") + ("…" if end < len(content) else "")
                snippets.append(snippet)
                if len(snippets) >= 2:
                    break
        results.append({
            "id": doc["chat_id"],
            "title": doc.get("title", "제목 없음"),
            "snippets": snippets,
        })
    return results

def make_title_from_messages(messages):
    for msg in messages:
        if msg["role"] == "user":
            text = msg["content"].strip().replace("\n", " ")
            return text[:20] if len(text) > 20 else text
    return "새 대화"

def get_chat_avatar(role: str):
    return None  # Streamlit 기본 아바타 (사용자/AI 말풍선 스타일 구분에 사용)

# ---------------------------------
# 프롬프트
# ---------------------------------
def build_system_prompt(answer_length: str, agent_role: str = "", extra_context: str = "") -> str:
    if answer_length == "짧게":
        length_rule = "답변은 핵심만 5~7문장으로 간단히 설명한다."
    elif answer_length == "보통":
        length_rule = "답변은 8~12문장 정도로 설명한다."
    else:
        length_rule = "답변은 충분히 자세하게 설명하고, 필요하면 예시와 항목 정리를 포함한다."

    role_instruction = ""
    if agent_role and agent_role.strip():
        role_instruction = f"\n추가 역할 지시:\n- {agent_role.strip()}\n- 위 역할의 관점/톤을 유지하되, 사실을 지어내지는 않는다.\n"

    return f"""
너는 친절하고 유능한 한국어 AI 챗봇이다.
물어보는 언어에 맞게 대답한다.
모르는 내용은 추측하지 말고 불확실하다고 말한다.
사용자가 파일을 첨부한 경우 첨부 내용을 우선 참고한다.
사용자가 이미지(여권, 비자, 신분증, 계약서, 문서 캡처 등)를 첨부하면 이미지 자체를 직접 판독해서 답변한다.

이미지에서 특히 아래 정보가 있으면 정리한다.
- 이름
- 여권번호
- 국적
- 생년월일
- 발급일
- 만료일
- 비자 종류
- 체류기간

생년월일, 발급일, 만료일은 가능하면 YYYY-MM-DD 형태로 정리한다.
확실하지 않은 값은 추정이라고 표시하거나 비워둘 수 있다.
이미지 속 텍스트가 흐리거나 일부 가려져 있으면 보이는 범위 내에서만 답변한다.
사용자가 표, 엑셀, 리스트, 정리본을 요청하면 가능하면 JSON 배열 또는 표 형태로 구조화해서 제공한다.

사용자가 HTML/CSS/JS 코드 또는 웹 화면 마크업을 요청하면:
- 가능하면 반드시 ```html``` / ```css``` / ```javascript``` 코드블록으로 나누어 제공한다.
- HTML은 바로 브라우저에서 렌더 가능한 형태로 작성한다.
- CSS가 있으면 별도 ```css``` 블록으로 준다.
- 필요한 경우 간단한 JS도 ```javascript``` 블록으로 준다.

답변 구성:
- 핵심 결론, 중요한 수치, 결정 사항은 **굵게** 표시한다 (한 답변에 2~4곳, 남발하지 않는다).
- 답변이 길어지면(대략 8문장 이상이거나 표·목록이 여러 개) 맨 앞에 핵심 요약을 2~4문장으로 쓰고,
  그 다음 줄에 정확히 `<!--details-->` 한 줄만 쓴 뒤, 그 아래에 세부 내용을 쓴다.
- 짧은 답변이나 코드만 요청한 경우에는 `<!--details-->` 를 쓰지 않는다. 코드블록 안에는 절대 쓰지 않는다.

파일과 다운로드:
- PDF, 엑셀, 이미지 등 파일을 만들었다거나 다운로드 링크/버튼이 있다고 말하지 않는다.
- 다운로드 버튼은 앱이 실제 파일을 만든 경우에만 화면에 따로 표시된다.

웹검색 결과가 함께 제공된 경우, 그 결과를 참고해서 답변하되 검색 결과에 없는 내용을 지어내지 않는다.
관련 이미지 검색 결과가 함께 제공된 경우, 시각적으로 참고할 수 있다고만 생각하고 사실관계는 텍스트 검색 결과를 우선한다.
{role_instruction}
{extra_context}

{length_rule}
"""

# ---------------------------------
# 세션 초기화
# ---------------------------------
if "chat_paste_hint" not in st.session_state:
    st.session_state.chat_paste_hint = ""
    
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = None

if "uploaded_files_cache" not in st.session_state:
    st.session_state.uploaded_files_cache = []

if "answer_length" not in st.session_state:
    st.session_state.answer_length = "보통"

if "model_name" not in st.session_state:
    st.session_state.model_name = "gpt-4.1-mini"

if "reasoning_effort" not in st.session_state:
    st.session_state.reasoning_effort = "medium"

if "last_result_df" not in st.session_state:
    st.session_state.last_result_df = None

if "last_preview_html" not in st.session_state:
    st.session_state.last_preview_html = None

if "last_preview_mode" not in st.session_state:
    st.session_state.last_preview_mode = "code"

if "last_preview_blocks" not in st.session_state:
    st.session_state.last_preview_blocks = {"html": "", "css": "", "js": ""}

if "use_web_search" not in st.session_state:
    st.session_state.use_web_search = True

if "auto_search_only" not in st.session_state:
    st.session_state.auto_search_only = True

if "show_search_images" not in st.session_state:
    st.session_state.show_search_images = True

if "chat_search_query" not in st.session_state:
    st.session_state.chat_search_query = ""

if "rag_enabled" not in st.session_state:
    st.session_state.rag_enabled = False

if "rag_indexing" not in st.session_state:
    st.session_state.rag_indexing = False

if "show_web_sources" not in st.session_state:
    st.session_state.show_web_sources = True

if "last_generated_images" not in st.session_state:
    st.session_state.last_generated_images = []

if "last_generated_prompt" not in st.session_state:
    st.session_state.last_generated_prompt = ""

if "is_generating" not in st.session_state:
    st.session_state.is_generating = False

if "stop_generation" not in st.session_state:
    st.session_state.stop_generation = False

if "current_project_id" not in st.session_state:
    st.session_state.current_project_id = None

if "quick_mode" not in st.session_state:
    st.session_state.quick_mode = None

if "pending_submission" not in st.session_state:
    st.session_state.pending_submission = None

if "sb_filter_period" not in st.session_state:
    st.session_state.sb_filter_period = "전체"

if "sb_filter_text" not in st.session_state:
    st.session_state.sb_filter_text = ""

if "sb_projects_open" not in st.session_state:
    st.session_state.sb_projects_open = True

if "sb_recent_open" not in st.session_state:
    st.session_state.sb_recent_open = True

if "deep_think" not in st.session_state:
    st.session_state.deep_think = False

if "tool_pills" not in st.session_state:
    st.session_state.tool_pills = [
        key for key, on in (
            ("web", st.session_state.use_web_search),
            ("think", st.session_state.deep_think),
            ("rag", st.session_state.rag_enabled),
        ) if on
    ]

if "last_paste_signature" not in st.session_state:
    st.session_state.last_paste_signature = ""

# ---------------------------------
# 로그인 화면
# ---------------------------------
if not st.session_state.logged_in:

    st.markdown("""
    <style>
    /* 로그인 전용 — 블록 컨테이너 풀스크린으로 */
    .block-container {
        max-width: 100% !important;
        padding: 0 !important;
    }

    /* ── 배경 블롭 ── */
    .login-blob {
        position: fixed;
        border-radius: 50%;
        pointer-events: none;
        z-index: 0;
        filter: blur(60px);
    }

    /* ── 카드 래퍼 ── */
    .login-card {
        background: rgba(255,255,255,0.82);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(212,201,184,0.7);
        border-radius: 28px;
        padding: 48px 44px 40px;
        box-shadow:
            0 4px 24px rgba(44,36,22,0.08),
            0 1px 4px rgba(44,36,22,0.06);
        margin-bottom: 1.5rem;
    }

    .login-logo {
        font-size: 3.2rem;
        line-height: 1;
        margin-bottom: 0.6rem;
        display: block;
        text-align: center;
    }
    .login-title {
        font-family: 'Crimson Pro', Georgia, serif;
        font-size: 2rem;
        font-weight: 600;
        color: #2c2416;
        text-align: center;
        margin-bottom: 0.3rem;
        letter-spacing: -0.01em;
    }
    .login-subtitle {
        font-size: 0.88rem;
        color: #8a7560;
        text-align: center;
        margin-bottom: 2.2rem;
    }
    .login-label {
        font-size: 0.82rem;
        font-weight: 600;
        color: #6b5e4e;
        margin-bottom: 0.3rem;
        display: block;
    }

    /* 입력 필드 */
    .stTextInput > div > div > input {
        border-radius: 14px !important;
        border: 1.5px solid #d4c9b8 !important;
        background: #faf7f3 !important;
        color: #2c2416 !important;
        padding: 0.65rem 1rem !important;
        font-size: 0.95rem !important;
    }
    .stTextInput > div > div > input:focus {
        border-color: #c17f3e !important;
        box-shadow: 0 0 0 3px rgba(193,127,62,0.14) !important;
        background: #ffffff !important;
    }

    /* 로그인 버튼 */
    .stButton > button {
        background: linear-gradient(135deg, #c17f3e 0%, #a66a2c 100%) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 14px !important;
        font-size: 0.97rem !important;
        font-weight: 600 !important;
        padding: 0.7rem 1rem !important;
        letter-spacing: 0.02em !important;
        box-shadow: 0 4px 14px rgba(193,127,62,0.35) !important;
        transition: all 0.2s ease !important;
        margin-top: 0.6rem !important;
    }
    .stButton > button:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 6px 20px rgba(193,127,62,0.45) !important;
    }
    .stButton > button:active {
        transform: translateY(0px) !important;
    }

    /* divider 점 장식 */
    .login-dots {
        display: flex;
        justify-content: center;
        gap: 6px;
        margin-top: 1.8rem;
    }
    .login-dot {
        width: 6px; height: 6px;
        border-radius: 50%;
        background: #d4c9b8;
    }
    .login-dot.active { background: #c17f3e; }
    </style>

    <!-- 배경 블롭 3개 -->
    <div class="login-blob" style="
        width:520px; height:520px;
        top:-140px; right:-140px;
        background: radial-gradient(circle, rgba(193,127,62,0.22) 0%, transparent 70%);
    "></div>
    <div class="login-blob" style="
        width:420px; height:420px;
        bottom:-120px; left:-120px;
        background: radial-gradient(circle, rgba(44,36,22,0.13) 0%, transparent 70%);
    "></div>
    <div class="login-blob" style="
        width:300px; height:300px;
        top:55%; left:55%;
        background: radial-gradient(circle, rgba(193,127,62,0.10) 0%, transparent 70%);
    "></div>
    """, unsafe_allow_html=True)

    # 상단 여백
    st.markdown("<div style='height:60px'></div>", unsafe_allow_html=True)

    # 좌우 여백으로 중앙 카드
    left, center, right = st.columns([1, 1.1, 1])

    with center:
        st.markdown("""
        <div class="login-card">
            <span class="login-logo">🤖</span>
            <div class="login-title">Hazel</div>
            <div class="login-subtitle">계속하려면 로그인하세요</div>
        </div>
        """, unsafe_allow_html=True)

        login_username = st.text_input(
            "아이디",
            placeholder="아이디를 입력하세요",
        )
        login_password = st.text_input(
            "비밀번호",
            type="password",
            placeholder="비밀번호를 입력하세요",
        )

        if st.button("로그인", use_container_width=True):
            if verify_login(login_username, login_password):
                st.session_state.logged_in = True
                st.session_state.username = login_username
                st.rerun()
            else:
                st.error("아이디 또는 비밀번호가 올바르지 않습니다.")

        st.markdown("""
        <div class="login-dots">
            <div class="login-dot active"></div>
            <div class="login-dot"></div>
            <div class="login-dot"></div>
        </div>
        """, unsafe_allow_html=True)

    st.stop()

# ---------------------------------
# 화면 구성 상수
# ---------------------------------
APP_NAME = "CUSTOM AI"
BRAND_ICON_SVG = (
    "<svg width='20' height='20' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' "
    "stroke-linecap='round' stroke-linejoin='round'><rect x='3' y='7' width='18' height='13' rx='3'/>"
    "<path d='M12 7V4'/><circle cx='12' cy='3' r='1'/><path d='M9 13v1'/><path d='M15 13v1'/></svg>"
)

MODEL_LABELS = {
    "gpt-4o-mini":   "GPT-4o mini",
    "gpt-4.1-mini":  "GPT-4.1 mini",
    "gpt-4.1":       "GPT-4.1",
    "gpt-5.4":       "GPT-5.4",
    "gpt-6.2-sol":   "GPT-6.2 Sol ✨ 최신 (균형)",
    "gpt-6.2-astra": "GPT-6.2 Astra ✨ 최신 (최고 성능)",
    "o4-mini":       "o4-mini 🧠 추론",
    "o3":            "o3 🧠 추론 (고성능)",
}
MODEL_OPTIONS = list(MODEL_LABELS)
MODEL_SHORT_LABELS = {
    "gpt-4o-mini": "GPT-4o mini", "gpt-4.1-mini": "GPT-4.1 mini", "gpt-4.1": "GPT-4.1",
    "gpt-5.4": "GPT-5.4", "gpt-6.2-sol": "GPT-6.2 Sol", "gpt-6.2-astra": "GPT-6.2 Astra",
    "o4-mini": "o4-mini", "o3": "o3",
}
# '깊게 생각'을 켰는데 현재 모델이 추론 강도를 지원하지 않으면 이 모델로 답한다
DEEP_THINK_FALLBACK_MODEL = "gpt-6.2-sol"

QUICK_ACTIONS = {
    "doc": {
        "label": "문서 작성", "icon": ":material/description:",
        "placeholder": "어떤 문서를 작성할까요? (예: ERP 고도화 기획서 초안)",
        "instruction": "[작업 모드: 문서 작성]\n- 업무 문서(보고서·기획서·공지·메일) 형식으로 작성한다.\n- 제목, 개요, 본문(소제목), 결론/요청사항 순으로 구조화한다.\n- 바로 붙여 쓸 수 있게 완성된 문장으로 쓴다.",
    },
    "data": {
        "label": "데이터 분석", "icon": ":material/bar_chart:",
        "placeholder": "엑셀/CSV를 + 로 첨부하고 궁금한 점을 적어 주세요",
        "instruction": "[작업 모드: 데이터 분석]\n- 첨부 데이터의 구조(행/열, 주요 컬럼)를 먼저 요약한다.\n- 핵심 수치, 추세, 이상치, 인사이트를 정리하고 근거 수치를 함께 쓴다.\n- 집계 결과는 표(JSON 배열 또는 마크다운 표)로 제공한다.",
    },
    "research": {
        "label": "딥리서치", "icon": ":material/language:",
        "placeholder": "조사할 주제를 입력하세요 (웹 검색 + 깊은 추론)",
        "instruction": "[작업 모드: 딥리서치]\n- 제공된 검색 결과를 교차 검증해 종합한다.\n- 요약 → 상세 분석 → 시사점 → 출처 순으로 정리한다.\n- 출처가 불분명하거나 상충하는 내용은 그렇다고 밝힌다.",
    },
    "image": {
        "label": "이미지 생성", "icon": ":material/image:",
        "placeholder": "만들고 싶은 이미지를 설명해 주세요",
        "instruction": "",
    },
    "minutes": {
        "label": "회의록 작성", "icon": ":material/mic:",
        "placeholder": "회의 메모나 녹취 텍스트를 붙여넣거나 첨부해 주세요",
        "instruction": "[작업 모드: 회의록 작성]\n- 회의 개요(일시·참석자·목적), 안건별 논의 내용, 결정 사항, 액션 아이템 순으로 정리한다.\n- 액션 아이템은 표(담당자 | 할 일 | 기한)로 정리한다.\n- 원문에 없는 내용은 만들지 않고, 빠진 정보는 '미정'으로 둔다.",
    },
    "code": {
        "label": "코드 작성", "icon": ":material/code:",
        "placeholder": "어떤 코드를 작성할까요?",
        "instruction": "[작업 모드: 코드 작성]\n- 동작하는 완성 코드를 언어가 표시된 코드블록으로 제공한다.\n- 핵심 설명은 짧게, 실행 방법과 주의점을 함께 쓴다.",
    },
}

TOOL_OPTIONS = {
    "web": ":material/language: 웹 검색",
    "think": ":material/psychology: 깊게 생각",
    "rag": ":material/library_books: 문서 참고",
}

# ---------------------------------
# 화면 상태 전환
# ---------------------------------
def reset_chat_view_state():
    st.session_state.uploaded_files_cache = []
    st.session_state.last_result_df = None
    st.session_state.last_preview_html = None
    st.session_state.last_preview_blocks = {"html": "", "css": "", "js": ""}
    st.session_state.last_generated_images = []
    st.session_state.last_generated_prompt = ""
    st.session_state.last_paste_signature = ""
    st.session_state.quick_mode = None
    st.session_state.pending_submission = None

def start_new_chat(project_id: str = None):
    """새 대화 초안. 실제 대화 문서는 첫 메시지를 보낼 때 만든다."""
    st.session_state.current_chat_id = None
    st.session_state.current_project_id = project_id
    reset_chat_view_state()

def open_chat(chat_id: str):
    st.session_state.current_chat_id = chat_id
    st.session_state.current_project_id = load_chat(chat_id).get("project_id")
    reset_chat_view_state()

def delete_chat_action(chat_id: str):
    delete_chat(chat_id)
    if st.session_state.current_chat_id == chat_id:
        start_new_chat(st.session_state.current_project_id)

def set_quick_mode(mode: str):
    st.session_state.quick_mode = None if st.session_state.quick_mode == mode else mode

def clear_quick_mode():
    st.session_state.quick_mode = None

def sync_tool_state():
    selected = st.session_state.get("tool_pills") or []
    st.session_state.use_web_search = "web" in selected
    st.session_state.deep_think = "think" in selected
    st.session_state.rag_enabled = "rag" in selected

def clear_attachments():
    st.session_state.uploaded_files_cache = []
    st.session_state.last_paste_signature = ""

def logout():
    reset_chat_view_state()
    st.session_state.logged_in = False
    st.session_state.username = None
    st.session_state.current_project_id = None
    if "current_chat_id" in st.session_state:
        del st.session_state["current_chat_id"]

def resolve_active_model() -> tuple:
    """이번 메시지에 쓸 (모델, 추론 강도). '깊게 생각'/딥리서치면 추론 강도를 높인다."""
    model = st.session_state.model_name
    effort = st.session_state.reasoning_effort
    if st.session_state.get("deep_think") or st.session_state.get("quick_mode") == "research":
        if not supports_reasoning_effort(model):
            model = DEEP_THINK_FALLBACK_MODEL
        effort = "high"
    return model, effort

def build_extra_system_context(project, memory: str, quick_mode: str) -> str:
    parts = []
    if project:
        block = f"[프로젝트: {project['name']}]\n이 대화는 '{project['name']}' 프로젝트에 속한다."
        if project.get("instructions"):
            block += f"\n프로젝트 지침:\n{project['instructions']}"
        parts.append(block)
    if memory and memory.strip():
        parts.append(f"[사용자 메모리 — 사용자가 기억해 달라고 한 정보]\n{memory.strip()}")
    mode = QUICK_ACTIONS.get(quick_mode or "")
    if mode and mode["instruction"]:
        parts.append(mode["instruction"])
    return "\n\n".join(parts)

def apply_quick_mode_to_route(route: dict, quick_mode: str, query: str) -> dict:
    """홈 화면 작업 카드(모드)에 맞춰 라우팅 결과를 보정."""
    route = dict(route)
    if quick_mode == "image":
        route.update(intent="image_generation", design_output="none")
        route["image_prompt"] = route.get("image_prompt") or query
    elif quick_mode == "research":
        route.update(needs_search=True, use_openai_web=True, use_naver_web=True, use_naver_news=True)
    elif quick_mode in ("doc", "data", "minutes", "code"):
        if route.get("intent") == "image_generation":
            route["intent"] = "chat"
        if quick_mode == "code" and route.get("design_output", "none") == "none":
            route["design_output"] = "code"
    return route

def process_attachments(files) -> tuple:
    """첨부 파일 → (모델용 텍스트 컨텍스트, 이미지 입력 목록, 오류 목록)."""
    file_context = ""
    image_inputs = []
    errors = []
    for f in files or []:
        ext = f.name.split(".")[-1].lower()
        try:
            if ext == "pdf":
                file_context += f"\n\n[PDF: {f.name}]\n{read_pdf(f)}"
            elif ext in ["xlsx", "xls"]:
                excel_text, _ = read_excel(f)
                file_context += f"\n\n[EXCEL: {f.name}]\n{excel_text}"
            elif ext == "csv":
                csv_text, _ = read_csv(f)
                file_context += f"\n\n[CSV: {f.name}]\n{csv_text}"
            elif ext == "pptx":
                file_context += f"\n\n[PPTX: {f.name}]\n{read_ppt(f)}"
            elif ext == "docx":
                file_context += f"\n\n[DOCX: {f.name}]\n{read_docx(f)}"
            elif ext == "txt":
                file_context += f"\n\n[TXT: {f.name}]\n{read_txt(f)}"
            elif ext in ["png", "jpg", "jpeg", "webp"]:
                file_context += f"""
[이미지 파일: {f.name}]
이 이미지는 사용자가 첨부한 원본 이미지입니다.
OCR 전처리 텍스트는 제공하지 않으니, 필요한 경우 이미지 자체를 직접 분석하세요.
여권, 비자, 신분증, 문서 이미지, 캡처 화면일 수 있으므로
이름, 여권번호, 국적, 생년월일, 발급일, 만료일, 비자 종류, 체류기간 등의 정보가 보이면 정리하세요.
"""
                image_inputs.append({
                    "type": "input_image",
                    "image_url": f"data:{f.type};base64,{image_to_base64(f)}"
                })
        except Exception as e:
            errors.append(f"{f.name} 처리 중 오류: {e}")
    return file_context, image_inputs, errors

# ---------------------------------
# 다이얼로그
# ---------------------------------
@st.dialog("대화 검색", width="large")
def search_dialog():
    keyword = st.text_input("검색어", placeholder="제목이나 대화 내용으로 검색", key="dlg_search_q")
    if not keyword.strip():
        st.caption("키워드를 입력하면 모든 대화(프로젝트 포함)에서 찾아요.")
        return
    results = search_chats(keyword)
    if not results:
        st.caption("검색 결과 없음")
        return
    st.caption(f"검색 결과 {len(results)}건")
    for res in results:
        if st.button(res["title"], key=f"dlg_srch_{res['id']}", icon=":material/chat_bubble_outline:",
                     use_container_width=True):
            open_chat(res["id"])
            st.rerun()
        for snippet in res["snippets"]:
            st.caption(f"…{snippet}…")

@st.dialog("메모리")
def memory_dialog():
    st.caption("여기 적은 내용은 모든 대화에서 AI가 참고합니다. 내 역할, 담당 시스템, 선호하는 답변 형식 등을 적어 두세요.")
    text = st.text_area(
        "메모리",
        value=get_user_memory(),
        height=220,
        placeholder="예: 나는 사내 IT 담당자이고 ERP와 BTMS 운영을 맡고 있어.\n답변은 표 위주로 간결하게 정리해줘.",
        label_visibility="collapsed",
    )
    if st.button("저장", type="primary", use_container_width=True):
        set_user_memory(text)
        st.toast("메모리를 저장했어요")
        st.rerun()

@st.dialog("파일 보관함", width="large")
def files_dialog():
    st.caption("문서를 올려 두면 입력창 아래 **📚 문서 참고**를 켰을 때 관련 내용을 찾아 답변에 활용합니다.")
    rag_username = st.session_state.get("username", "guest")

    rag_upload = st.file_uploader(
        "문서 인덱싱 (PDF / DOCX / PPTX / TXT)",
        type=RAG_FILE_TYPES,
        key="rag_uploader",
    )

    rag_result = st.session_state.pop("rag_index_result", None)
    if rag_result:
        level, msg = rag_result
        (st.success if level == "success" else st.error)(msg)

    if rag_upload and not st.session_state.rag_indexing:
        if st.button("보관함에 추가", type="primary", use_container_width=True):
            st.session_state.rag_indexing = True
            try:
                with st.spinner(f"'{rag_upload.name}' 임베딩 중..."):
                    raw_text, read_error = extract_text_for_rag(rag_upload)
                    if read_error:
                        st.session_state.rag_index_result = ("error", f"문서 읽기 실패: {read_error}")
                    else:
                        doc_id = hashlib.md5(f"{rag_username}{rag_upload.name}".encode()).hexdigest()
                        n = index_document(rag_username, doc_id, rag_upload.name, raw_text)
                        st.session_state.rag_index_result = ("success", f"'{rag_upload.name}' 완료: {n}개 청크 저장됨")
            except Exception as e:
                st.session_state.rag_index_result = ("error", f"인덱싱 중 오류: {e}")
            finally:
                st.session_state.rag_indexing = False
            st.rerun(scope="fragment")

    rag_docs = list_rag_docs(rag_username)
    st.markdown(f"**보관된 문서 {len(rag_docs)}건**")
    if not rag_docs:
        st.caption("보관된 문서 없음")
    for doc in rag_docs:
        col_d1, col_d2 = st.columns([8, 1], vertical_alignment="center")
        with col_d1:
            st.markdown(f":material/draft: {doc['filename']} <span style='color:#888'>({doc['chunks']}청크)</span>",
                        unsafe_allow_html=True)
        with col_d2:
            if st.button("", icon=":material/delete:", key=f"rag_del_{doc['doc_id']}", type="tertiary"):
                delete_rag_doc(rag_username, doc["doc_id"])
                st.rerun(scope="fragment")

@st.dialog("예약 작업")
def schedule_dialog():
    st.info("준비 중인 기능이에요. 정해진 시간에 뉴스 브리핑, 리포트 요약 같은 작업을 자동으로 실행할 수 있게 할 예정입니다.")

@st.dialog("여권 · 비자 분석", width="large")
def passport_dialog():
    st.caption("이미지를 업로드하면 AI가 자동으로 정보를 추출합니다. 채팅과 별도로 동작합니다.")
    passport_files = st.file_uploader(
        "여권 · 비자 · 외국인등록증 이미지",
        type=["png", "jpg", "jpeg", "webp"],
        accept_multiple_files=True,
        key="passport_uploader"
    )
    if not passport_files:
        return

    thumb_cols = st.columns(min(len(passport_files), 4))
    for idx, pf in enumerate(passport_files):
        with thumb_cols[idx % 4]:
            st.image(pf, caption=pf.name, use_container_width=True)

    if st.button("분석하기", type="primary", use_container_width=True, key="passport_analyze_btn"):
        with st.spinner("AI가 이미지를 분석 중입니다..."):
            p_raw, p_df = analyze_passport_images(passport_files)

        if p_df is not None and not p_df.empty:
            st.success("분석 완료!")
            st.dataframe(p_df, use_container_width=True)
            st.download_button(
                label="📥 Excel 다운로드",
                data=dataframe_to_excel_bytes(p_df, sheet_name="여권비자분석"),
                file_name="passport_visa_result.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="passport_excel_dl"
            )
        else:
            st.warning("정보를 추출하지 못했습니다. 이미지를 확인해주세요.")
            if p_raw:
                with st.expander("AI 원본 응답"):
                    st.text(p_raw)

@st.dialog("관리자 대시보드", width="large")
def admin_dialog():
    stats = get_usage_stats()
    projects = {p["id"]: p["name"] for p in list_projects()}
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("대화", f"{stats['chats']:,}")
    c2.metric("메시지", f"{stats['messages']:,}")
    c3.metric("프로젝트", f"{len(projects):,}")
    c4.metric("보관 문서", f"{len(list_rag_docs(st.session_state.get('username', 'guest'))):,}")

    if stats["by_project"]:
        st.markdown("**프로젝트별 사용량**")
        st.dataframe(
            pd.DataFrame([
                {
                    "프로젝트": projects.get(r["_id"], "프로젝트 없음") if r["_id"] else "프로젝트 없음",
                    "대화": r["chats"],
                    "메시지": r["messages"],
                }
                for r in sorted(stats["by_project"], key=lambda r: -r["messages"])
            ]),
            use_container_width=True,
            hide_index=True,
        )
    st.caption(f"현재 로그인한 사용자({st.session_state.username}) 기준 통계입니다.")

@st.dialog("새 프로젝트")
def new_project_dialog():
    name = st.text_input("프로젝트 이름", max_chars=40, placeholder="예: BTMS 리뉴얼")
    instructions = st.text_area(
        "프로젝트 지침 (선택)",
        height=150,
        placeholder="이 프로젝트의 모든 대화에 적용할 배경과 규칙을 적어 주세요.\n예: BTMS 리뉴얼 프로젝트야. 일정은 2027년 3월 오픈, 산출물은 화면설계서와 요구사항 정의서야.",
    )
    if st.button("만들기", type="primary", use_container_width=True, disabled=not name.strip()):
        project_id = create_project(name, instructions)
        start_new_chat(project_id)
        st.rerun()

@st.dialog("프로젝트 설정")
def project_settings_dialog(project: dict):
    name = st.text_input("프로젝트 이름", value=project["name"], max_chars=40)
    instructions = st.text_area("프로젝트 지침", value=project.get("instructions", ""), height=160)
    if st.button("저장", type="primary", use_container_width=True, disabled=not name.strip()):
        update_project(project["id"], name, instructions)
        st.rerun()

    st.divider()
    confirm = st.checkbox("프로젝트를 삭제합니다 (대화는 '최근 대화'로 옮겨집니다)")
    if st.button("프로젝트 삭제", use_container_width=True, disabled=not confirm):
        delete_project(project["id"])
        if st.session_state.current_project_id == project["id"]:
            st.session_state.current_project_id = None
        st.rerun()

# ---------------------------------
# 사이드바 (대화 처리 후 맨 마지막에 그려 새 대화/제목이 바로 반영되게 함)
# ---------------------------------
SIDEBAR_PERIODS = {"전체": None, "오늘": 0, "7일": 7}

def chat_passes_filter(chat: dict) -> bool:
    """사이드바 필터(제목 검색 · 기간)에 맞는 대화인지."""
    keyword = (st.session_state.get("sb_filter_text") or "").strip().lower()
    if keyword and keyword not in (chat.get("title") or "").lower():
        return False
    days = SIDEBAR_PERIODS.get(st.session_state.get("sb_filter_period") or "전체")
    if days is None:
        return True
    updated = chat.get("updated_at")
    if not isinstance(updated, datetime):
        return False
    now = datetime.utcnow()
    if days == 0:
        return updated.date() == now.date()
    return (now - updated).days < days

def sidebar_filter_active() -> bool:
    return bool((st.session_state.get("sb_filter_text") or "").strip()) or \
        (st.session_state.get("sb_filter_period") or "전체") != "전체"

def clear_sidebar_filter():
    st.session_state.sb_filter_text = ""
    st.session_state.sb_filter_period = "전체"

def toggle_session_flag(name: str):
    st.session_state[name] = not st.session_state.get(name, True)

def render_chat_row(chat: dict, scope: str):
    is_current = chat["id"] == st.session_state.current_chat_id
    with st.container(key=f"chatrow_{scope}_{chat['id']}"):
        col_title, col_del = st.columns([6, 1])
        with col_title:
            st.button(
                chat["title"] or "새 대화",
                key=f"open_{scope}_{chat['id']}",
                type="primary" if is_current else "tertiary",
                use_container_width=True,
                on_click=open_chat,
                args=(chat["id"],),
            )
        with col_del:
            with st.container(key=f"chatdel_{scope}_{chat['id']}"):
                st.button(
                    "",
                    icon=":material/close:",
                    key=f"del_{scope}_{chat['id']}",
                    type="tertiary",
                    help="대화 삭제",
                    on_click=delete_chat_action,
                    args=(chat["id"],),
                )

def render_sidebar():
    with st.sidebar:
        # ⑤ 자주 쓰는 동작(새 대화 · 목록 필터)은 사이드바 위에 고정
        with st.container(key="sb_top"):
            st.markdown(f"<div class='sb-brand'>{BRAND_ICON_SVG}{html.escape(APP_NAME)}</div>", unsafe_allow_html=True)
            st.button(
                "새 대화", icon=":material/add:", key="sb_new_chat",
                use_container_width=True, on_click=start_new_chat,
            )
            st.text_input(
                "대화 목록 필터", key="sb_filter_text", placeholder="대화 제목으로 거르기",
                label_visibility="collapsed",
            )
            st.pills(
                "기간", list(SIDEBAR_PERIODS), key="sb_filter_period",
                selection_mode="single", label_visibility="collapsed",
            )
            if sidebar_filter_active():
                st.button("필터 해제", icon=":material/filter_alt_off:", key="sb_filter_clear",
                          type="tertiary", on_click=clear_sidebar_filter)

        if st.button("대화 검색", icon=":material/search:", key="sb_search", type="tertiary"):
            search_dialog()
        if st.button("메모리", icon=":material/psychology:", key="sb_memory", type="tertiary"):
            memory_dialog()
        if st.button("파일 보관함", icon=":material/library_books:", key="sb_files", type="tertiary"):
            files_dialog()
        if st.button("예약 작업", icon=":material/schedule:", key="sb_schedule", type="tertiary"):
            schedule_dialog()
        if st.button("여권 · 비자 분석", icon=":material/badge:", key="sb_passport", type="tertiary"):
            passport_dialog()

        st.divider()
        # ⑥ 프로젝트 섹션 (접기/펼치기)
        projects_open = st.session_state.sb_projects_open
        with st.container(key="sb_proj_head"):
            col_label, col_add = st.columns([5, 1], vertical_alignment="center")
            with col_label:
                st.button(
                    "프로젝트", key="sb_toggle_projects", type="tertiary",
                    icon=":material/expand_more:" if projects_open else ":material/chevron_right:",
                    on_click=toggle_session_flag, args=("sb_projects_open",),
                )
            with col_add:
                if st.button("", icon=":material/add:", key="sb_new_project", type="tertiary", help="새 프로젝트"):
                    new_project_dialog()

        if projects_open:
            projects = list_projects()
            if not projects:
                st.caption("프로젝트를 만들면 관련 대화를 한곳에 모으고 공통 지침을 적용할 수 있어요.")
            for project in projects:
                selected = project["id"] == st.session_state.current_project_id
                st.button(
                    project["name"],
                    key=f"proj_{project['id']}",
                    icon=":material/folder_open:" if selected else ":material/folder:",
                    type="primary" if selected and st.session_state.current_chat_id is None else "tertiary",
                    use_container_width=True,
                    on_click=start_new_chat,
                    args=(project["id"],),
                )
                if selected:
                    with st.container(key=f"projkids_{project['id']}"):
                        project_chats = [c for c in list_chats(project_id=project["id"], limit=50) if chat_passes_filter(c)]
                        for chat in project_chats[:30]:
                            render_chat_row(chat, scope="p")
                        if not project_chats:
                            st.caption("조건에 맞는 대화가 없어요." if sidebar_filter_active() else "아직 대화가 없어요.")
                        if st.button("프로젝트 설정", icon=":material/settings:", key=f"proj_cfg_{project['id']}",
                                     type="tertiary", use_container_width=True):
                            project_settings_dialog(project)

        st.divider()
        # ⑥ 최근 대화 섹션 (접기/펼치기)
        recent_open = st.session_state.sb_recent_open
        st.button(
            "최근 대화", key="sb_toggle_recent", type="tertiary",
            icon=":material/expand_more:" if recent_open else ":material/chevron_right:",
            on_click=toggle_session_flag, args=("sb_recent_open",),
        )
        if recent_open:
            recent = [c for c in list_chats(project_id=None, limit=80) if chat_passes_filter(c)][:30]
            if not recent:
                st.caption("조건에 맞는 대화가 없어요." if sidebar_filter_active() else "아직 대화가 없어요.")
            for chat in recent:
                render_chat_row(chat, scope="r")

        st.divider()
        if st.button("관리자 대시보드", icon=":material/monitoring:", key="sb_admin", type="tertiary"):
            admin_dialog()

# ---------------------------------
# ⑤ 상단 고정 바 (경로 · 모델 · 답변 길이 · 설정 / 도구 · 작업 모드)
# ---------------------------------
def render_header(current_data: dict, current_project):
    with st.container(key="app_header"):
        with st.container(key="header_row"):
            col_crumb, col_model, col_len, col_cfg = st.columns([4, 2.3, 2.3, 0.7], vertical_alignment="center")
            with col_crumb:
                crumb_slot = st.empty()
                title = current_data.get("title") if st.session_state.current_chat_id else "새 대화"
                render_crumb(crumb_slot, current_project, title)
            with col_model:
                with st.container(key="header_model"):
                    if st.session_state.model_name not in MODEL_OPTIONS:
                        st.session_state.model_name = "gpt-4.1-mini"
                    st.session_state.model_name = st.selectbox(
                        "모델", MODEL_OPTIONS,
                        index=MODEL_OPTIONS.index(st.session_state.model_name),
                        format_func=lambda m: MODEL_SHORT_LABELS.get(m, m),
                        label_visibility="collapsed",
                        help="답변에 사용할 모델",
                    )
            with col_len:
                with st.container(key="header_length"):
                    len_opts = ["짧게", "보통", "자세히"]
                    if st.session_state.answer_length not in len_opts:
                        st.session_state.answer_length = "보통"
                    st.session_state.answer_length = st.segmented_control(
                        "답변 길이", len_opts, default=st.session_state.answer_length,
                        label_visibility="collapsed",
                    ) or st.session_state.answer_length
            with col_cfg:
                with st.container(key="header_cfg"):
                    with st.popover("", icon=":material/settings:", help="설정"):
                        render_settings_panel(current_data)

        with st.container(key="header_tools"):
            render_tool_bar()
    return crumb_slot

def render_crumb(slot, project, title: str):
    parts = []
    if project:
        parts.append(f"<span class='crumb-muted'>{html.escape(project['name'])} /</span>")
    parts.append(f"<span class='crumb-title'>{html.escape(title or '새 대화')}</span>")
    slot.markdown(" ".join(parts), unsafe_allow_html=True)

def render_settings_panel(current_data: dict):
    st.markdown("**모델 상세**")
    st.caption(MODEL_LABELS.get(st.session_state.model_name, st.session_state.model_name))
    if supports_reasoning_effort(st.session_state.model_name):
        effort_opts = reasoning_effort_options(st.session_state.model_name)
        if st.session_state.reasoning_effort not in effort_opts:
            st.session_state.reasoning_effort = "medium"
        st.session_state.reasoning_effort = st.select_slider(
            "추론 강도",
            options=effort_opts,
            value=st.session_state.reasoning_effort,
            format_func=lambda v: REASONING_EFFORT_LABELS.get(v, v),
        )

    st.markdown("**검색 설정**")
    st.session_state.auto_search_only = st.toggle(
        "검색이 필요한 질문만 자동 검색", value=st.session_state.auto_search_only,
        help="끄면 웹 검색이 켜져 있을 때 모든 질문에 검색을 사용합니다.",
    )
    st.session_state.show_search_images = st.toggle("네이버 이미지 보기", value=st.session_state.show_search_images)
    st.session_state.show_web_sources = st.toggle("OpenAI 웹 출처 보기", value=st.session_state.show_web_sources)

    st.markdown("**이 대화의 역할 (Agent)**")
    if st.session_state.current_chat_id:
        with st.form(key=f"agent_role_form_{st.session_state.current_chat_id}", border=False):
            edited_agent_role = st.text_input(
                "이 대화의 역할",
                value=current_data.get("agent_role", ""),
                placeholder="예: 너는 서비스 기획자야.",
                label_visibility="collapsed",
            )
            col_apply, col_clear = st.columns(2)
            apply_clicked = col_apply.form_submit_button("적용", use_container_width=True)
            clear_clicked = col_clear.form_submit_button("비우기", use_container_width=True)
        if apply_clicked or clear_clicked:
            update_chat_agent_role(st.session_state.current_chat_id, "" if clear_clicked else edited_agent_role)
            st.rerun()
    else:
        st.caption("대화를 시작한 뒤 설정할 수 있어요.")

    st.divider()
    st.caption(f"로그인: {st.session_state.username}")
    st.button("로그아웃", icon=":material/logout:", use_container_width=True, on_click=logout)

# ---------------------------------
# 입력창 / 도구 막대
# ---------------------------------
chat_input_file_types = [
    "pdf", "xlsx", "xls", "csv",
    "pptx", "docx", "txt",
    "png", "jpg", "jpeg", "webp"
]

def mount_clipboard_image_bridge(chat_key: str):
    st.html(
        f"""
        <script>
        (() => {{
          const ROOT_CLASS = "st-key-{chat_key}";
          if (window.__clipboard_bridge_installed__ === ROOT_CLASS) return;
          window.__clipboard_bridge_installed__ = ROOT_CLASS;

          function findRoot() {{
            return document.querySelector("." + ROOT_CLASS);
          }}

          function findTextarea(root) {{
            if (!root) return null;
            return root.querySelector("textarea");
          }}

          function findFileInput(root) {{
            if (!root) return null;
            return root.querySelector('input[type="file"]');
          }}

          function showBadge(root, text) {{
            if (!root) return;
            let badge = root.querySelector(".clipboard-paste-badge");
            if (!badge) {{
              badge = document.createElement("div");
              badge.className = "clipboard-paste-badge";
              badge.style.cssText = `
                margin-top: 6px;
                font-size: 12px;
                color: #2563eb;
                background: #eff6ff;
                border: 1px solid #bfdbfe;
                border-radius: 999px;
                padding: 4px 10px;
                display: inline-block;
              `;
              root.appendChild(badge);
            }}
            badge.textContent = text;
            clearTimeout(badge._timer);
            badge._timer = setTimeout(() => {{
              if (badge) badge.remove();
            }}, 2500);
          }}

          async function attachClipboardImage(blob) {{
            const root = findRoot();
            const fileInput = findFileInput(root);
            const textarea = findTextarea(root);

            if (!root || !fileInput) return;

            const fileName = `clipboard_${{Date.now()}}.png`;
            const file = new File([blob], fileName, {{
              type: blob.type || "image/png",
              lastModified: Date.now()
            }});

            const dt = new DataTransfer();

            const existingFiles = Array.from(fileInput.files || []);
            for (const f of existingFiles) {{
              dt.items.add(f);
            }}
            dt.items.add(file);

            fileInput.files = dt.files;
            fileInput.dispatchEvent(new Event("change", {{ bubbles: true }}));
            fileInput.dispatchEvent(new Event("input", {{ bubbles: true }}));

            showBadge(root, "📎 클립보드 이미지 첨부됨 · Enter로 전송");
            if (textarea) {{
              textarea.focus();
            }}
          }}

          document.addEventListener("paste", async (event) => {{
            const root = findRoot();
            const textarea = findTextarea(root);
            if (!root || !textarea) return;

            const active = document.activeElement;
            const isChatFocused = active === textarea || root.contains(active);
            if (!isChatFocused) return;

            const items = Array.from(event.clipboardData?.items || []);
            const imageItem = items.find(item => item.type && item.type.startsWith("image/"));
            if (!imageItem) return;

            const blob = imageItem.getAsFile();
            if (!blob) return;

            event.preventDefault();
            await attachClipboardImage(blob);
          }}, true);
        }})();
        </script>
        """,
        unsafe_allow_javascript=True,
    )

def _files_signature(files):
    if not files:
        return ""
    parts = []
    for f in files:
        try:
            raw = f.getvalue()
        except Exception:
            f.seek(0)
            raw = f.read()
            f.seek(0)
        digest = hashlib.sha1(raw).hexdigest()
        parts.append(f"{getattr(f, 'name', 'file')}:{digest}")
    return "|".join(parts)

def render_chat_input(placeholder: str) -> tuple:
    """채팅 입력창. (텍스트, 첨부 파일 목록) 반환."""
    legacy_files = []
    try:
        chat_payload = st.chat_input(
            placeholder,
            accept_file="multiple",
            file_type=chat_input_file_types,
            key="main_chat_input_with_file",
        )
    except Exception:
        chat_payload = st.chat_input(placeholder, key="main_chat_input_fallback")
        legacy_files = st.file_uploader(
            "파일 첨부(호환 모드)",
            type=chat_input_file_types,
            accept_multiple_files=True,
            key="legacy_chat_uploader",
            label_visibility="collapsed",
        ) or []

    mount_clipboard_image_bridge("main_chat_input_with_file")

    text, files = "", []
    if isinstance(chat_payload, str):
        text = chat_payload.strip()
    elif chat_payload is not None:
        text = (getattr(chat_payload, "text", "") or "").strip()
        files.extend(list(getattr(chat_payload, "files", []) or []))
    files.extend(list(legacy_files))

    unique_files, seen = [], set()
    for f in files:
        sig = _files_signature([f])
        if sig and sig not in seen:
            seen.add(sig)
            unique_files.append(f)
    return text, unique_files

def render_tool_bar():
    """상단 바 2행: 도구(웹 검색 / 깊게 생각 / 문서 참고) · 작업 모드 · 첨부 상태. 선택 상태는 채운 칩."""
    col_tools, col_mode = st.columns([5, 3], vertical_alignment="center")
    with col_tools:
        st.pills(
            "도구",
            options=list(TOOL_OPTIONS),
            format_func=lambda k: TOOL_OPTIONS[k],
            selection_mode="multi",
            key="tool_pills",
            on_change=sync_tool_state,
            label_visibility="collapsed",
        )
    with col_mode:
        mode = QUICK_ACTIONS.get(st.session_state.quick_mode or "")
        if mode:
            st.button(
                f"{mode['label']} 모드", icon=":material/close:", key="tb_clear_mode",
                on_click=clear_quick_mode, help="작업 모드 해제",
            )
    files = st.session_state.uploaded_files_cache
    if files:
        col_files, col_clear = st.columns([5, 1], vertical_alignment="center")
        names = ", ".join(getattr(f, "name", "파일") for f in files)
        col_files.caption(f":material/attach_file: 참고 중인 첨부 {len(files)}개: {names}")
        col_clear.button("비우기", key="tb_clear_files", type="tertiary", on_click=clear_attachments)
    if st.session_state.deep_think and not supports_reasoning_effort(st.session_state.model_name):
        st.caption(f"깊게 생각: {MODEL_SHORT_LABELS[DEEP_THINK_FALLBACK_MODEL]}(추론 강도 high)로 답합니다.")

def render_quick_actions():
    with st.container(key="quick_actions"):
        keys = list(QUICK_ACTIONS)
        for row in range(0, len(keys), 2):
            cols = st.columns(2)
            for col, key in zip(cols, keys[row:row + 2]):
                action = QUICK_ACTIONS[key]
                col.button(
                    action["label"],
                    icon=action["icon"],
                    key=f"qa_{key}",
                    type="primary" if st.session_state.quick_mode == key else "secondary",
                    use_container_width=True,
                    on_click=set_quick_mode,
                    args=(key,),
                )

DETAILS_MARKER = "<!--details-->"
AUTO_COLLAPSE_CHARS = 700

def split_answer(text: str) -> tuple:
    """모델이 넣은 <!--details--> 기준으로 (요약, 세부) 분리."""
    if DETAILS_MARKER in text:
        head, tail = text.split(DETAILS_MARKER, 1)
        return head.strip(), tail.strip()
    return text, ""

def auto_split_long(text: str, limit: int = AUTO_COLLAPSE_CHARS) -> tuple:
    """긴 답변을 문단 단위로 앞부분/나머지로 나눈다. 코드블록·표 중간은 자르지 않는다."""
    if len(text) <= limit * 1.6:
        return text, ""
    paragraphs = text.split("\n\n")
    head, size, in_fence = [], 0, False
    for i, para in enumerate(paragraphs):
        if para.count("```") % 2:
            in_fence = not in_fence
        head.append(para)
        size += len(para)
        if size >= limit and not in_fence and i < len(paragraphs) - 1:
            return "\n\n".join(head), "\n\n".join(paragraphs[i + 1:])
    return text, ""

def render_assistant_body(text: str, collapse_long: bool = False):
    """요약은 바로 보이고, 세부 내용은 접어서 보여준다."""
    head, tail = split_answer(text)
    label = "세부 내용 보기"
    if not tail and collapse_long:
        head, tail = auto_split_long(text)
        label = "나머지 내용 보기"
    st.markdown(head)
    if tail:
        with st.expander(label, expanded=False, icon=":material/unfold_more:"):
            st.markdown(tail)

def input_placeholder() -> str:
    mode = QUICK_ACTIONS.get(st.session_state.quick_mode or "")
    return mode["placeholder"] if mode else "무엇이든 물어보세요"

# ---------------------------------
# 현재 대화 로드
# ---------------------------------
sync_tool_state()

current_project = get_project(st.session_state.current_project_id)
if st.session_state.current_project_id and not current_project:
    st.session_state.current_project_id = None  # 삭제된 프로젝트

current_data = load_chat(st.session_state.get("current_chat_id"))
if "current_chat_id" not in st.session_state:
    st.session_state.current_chat_id = None
messages = current_data["messages"]
current_agent_role = current_data.get("agent_role", "").strip()
pending_submission = st.session_state.get("pending_submission")
is_empty_chat = not pending_submission and not any(m.get("role") == "user" for m in messages)

header_crumb_slot = render_header(current_data, current_project)

if current_agent_role:
    st.caption(f"🧠 이 대화의 역할: {current_agent_role}")

if is_empty_chat:
    # ---------------------------------
    # 홈 화면 (빈 대화): 인사 + 작업 카드 + 입력창
    # ---------------------------------
    with st.container(key="home"):
        if current_project:
            with st.container(key="hero_project"):
                st.caption(f":material/folder: {current_project['name']}")
        st.markdown(
            "<div class='hero-title'>무엇을 도와드릴까요?</div>"
            "<div class='hero-sub'>나만의 AI 업무 파트너</div>",
            unsafe_allow_html=True,
        )
        render_quick_actions()
        st.write("")
        user_input, new_files = render_chat_input(input_placeholder())
        st.markdown("<div class='input-hint'>Ctrl+V 이미지 첨부 · Enter 전송</div>", unsafe_allow_html=True)
else:
    # ---------------------------------
    # 이전 대화 출력
    # ---------------------------------
    last_assistant_idx = max((i for i, m in enumerate(messages) if m.get("role") == "assistant"), default=-1)
    for msg_idx, msg in enumerate(messages):
        with st.chat_message(msg["role"], avatar=get_chat_avatar(msg["role"])):
            if msg["role"] == "assistant":
                # 마지막 답변은 그대로, 이전의 긴 답변은 앞부분만 보이고 나머지는 접힘
                render_assistant_body(str(msg["content"]), collapse_long=msg_idx != last_assistant_idx)
            else:
                st.write(msg["content"])
            if msg.get("preview_html"):
                st.button(
                    "🖥 이 시안 다시 보기",
                    key=f"show_design_{st.session_state.current_chat_id}_{msg_idx}",
                    on_click=show_design_preview,
                    args=(msg["preview_html"],),
                )

    # 마지막 이미지 / HTML 미리보기 재표시 (새 메시지를 처리할 때는 새 결과로 대체되므로 생략)
    if not pending_submission:
        if st.session_state.last_generated_images:
            render_generated_images(st.session_state.last_generated_images)

        if st.session_state.last_preview_html:
            render_preview_panel(
                st.session_state.last_preview_html,
                st.session_state.last_preview_blocks,
                key_prefix=f"chat_{st.session_state.current_chat_id}_last",
                mode=st.session_state.get("last_preview_mode", "code"),
            )

    # 하단 고정 영역: 도구 막대 + 입력창
    with (getattr(st, "bottom", None) or st._bottom):  # st.bottom: Streamlit 최신 / _bottom: 구버전
        stop_button_slot = st.empty()
        if pending_submission:
            stop_button_slot.button("응답 멈춤", icon=":material/stop_circle:", key="stop_generation_btn",
                                    type="tertiary", on_click=lambda: st.session_state.update(stop_generation=True))
    user_input, new_files = render_chat_input(input_placeholder())

# 새 입력은 저장만 하고 다시 그린다 → 다음 실행에서 대화 화면으로 처리 (홈 화면에서도 일관된 레이아웃)
if (user_input or new_files) and not pending_submission:
    st.session_state.pending_submission = {"text": user_input, "files": new_files}
    st.rerun()

# ---------------------------------
# 메시지 처리
# ---------------------------------
st.session_state.pending_submission = None
has_chat_submission = bool(pending_submission)

if has_chat_submission:
    submitted_text = (pending_submission.get("text") or "").strip()
    chat_input_files = list(pending_submission.get("files") or [])

    if chat_input_files:
        st.session_state.uploaded_files_cache = chat_input_files
    if not submitted_text:
        submitted_text = "첨부한 파일(이미지/문서)을 분석해줘."

    # 이번 메시지에 첨부한 파일까지 포함해 컨텍스트 구성
    file_context, image_inputs, attachment_errors = process_attachments(st.session_state.uploaded_files_cache)
    for err in attachment_errors:
        st.error(err)

    quick_mode = st.session_state.quick_mode
    active_model, active_effort = resolve_active_model()
    extra_system_context = build_extra_system_context(current_project, get_user_memory(), quick_mode)

    if not st.session_state.current_chat_id:
        st.session_state.current_chat_id = create_new_chat(st.session_state.current_project_id)
    chat_id = st.session_state.current_chat_id

    messages.append({"role": "user", "content": submitted_text})

    if current_data.get("title") in ["새 대화", "제목 없음"]:
        new_title = make_title_from_messages(messages)
        current_data["title"] = new_title
        update_chat_title(chat_id, new_title)
        render_crumb(header_crumb_slot, current_project, new_title)

    append_message(chat_id, "user", submitted_text)

    with st.chat_message("user", avatar=get_chat_avatar("user")):
        st.write(submitted_text)
        if chat_input_files:
            for f in chat_input_files:
                file_name = getattr(f, "name", "첨부 파일")
                ext = file_name.split(".")[-1].lower() if "." in file_name else ""
                if ext in ["png", "jpg", "jpeg", "webp"]:
                    try:
                        f.seek(0)
                    except Exception:
                        pass
                    st.image(f, caption=file_name, width=220)
                else:
                    st.caption(f"첨부 파일: {file_name}")

    with st.chat_message("assistant", avatar=get_chat_avatar("assistant")):
        placeholder = st.empty()
        full_text = ""
        st.session_state.is_generating = True
        st.session_state.stop_generation = False
        runtime_state = get_default_runtime_state()
        naver_results_map = runtime_state["naver_results_map"]
        openai_web_sources = runtime_state["openai_web_sources"]
        generated_images = runtime_state["generated_images"]
        search_plan = runtime_state["search_plan"]
        do_search = runtime_state["do_search"]
        usage_input_tokens = 0
        usage_output_tokens = 0
        usage_reasoning_tokens = 0
        rag_chunks_used = []
        route = {"design_output": "none", "reuse_last_design": False, "wants_pdf": False}
        preview_mode = False
        reused_preview_html = None

        try:
            history_for_model = []
            for msg in messages[:-1]:
                history_for_model.append({
                    "role": msg["role"],
                    "content": message_content_for_model(msg)
                })

            has_image_attachment = bool(image_inputs) or any(
                str(getattr(f, "type", "")).lower().startswith("image/")
                for f in (chat_input_files or [])
            )
            placeholder.caption("🔀 요청 분석 중...")
            route = route_request(submitted_text, history_for_model, has_image_attachment)
            route = apply_quick_mode_to_route(route, quick_mode, submitted_text)
            placeholder.empty()

            # '시안 보여주기' vs '코드 제공' 구분
            preview_mode = route.get("design_output") == "preview"
            if preview_mode and route.get("reuse_last_design"):
                reused_preview_html = find_latest_design_html(messages[:-1])

            if (
                route["intent"] == "image_generation"
                and route.get("design_output", "none") == "none"
                and not should_prioritize_code_preview(submitted_text, chat_input_files)
            ):
                image_prompt = route["image_prompt"]
                image_spec = build_image_generation_spec(submitted_text, image_prompt, mode=route["image_mode"])
                placeholder.info("🎨 이미지 생성 중입니다... 잠시만 기다려주세요.")
                generated_images = generate_openai_image(
                    image_spec["prompt"],
                    size=image_spec["size"],
                    quality=image_spec["quality"]
                )
                st.session_state.last_generated_images = generated_images
                st.session_state.last_generated_prompt = image_spec["prompt"]

                if generated_images:
                    full_text = f"""요청한 이미지 생성이 완료되었습니다. 아래에서 결과를 확인하고 다운로드할 수 있어요.

적용 모드: {image_spec["mode"]}
프롬프트: {image_prompt}"""
                    placeholder.markdown(full_text)
                else:
                    full_text = "이미지 생성 결과를 받지 못했습니다. 프롬프트를 조금 더 구체적으로 적어 주세요."
                    placeholder.warning(full_text)
            else:
                st.session_state.last_generated_images = []
                st.session_state.last_generated_prompt = ""

                force_search = False
                if (st.session_state.use_web_search or quick_mode == "research") and not reused_preview_html:
                    if st.session_state.auto_search_only:
                        do_search = route["needs_search"]
                    else:
                        do_search = force_search = True

                search_plan = (
                    build_search_plan_from_route(route, force_search=force_search)
                    if do_search else {"mode_labels": ["일반 응답"]}
                )
                search_query = search_plan.get("search_query") or submitted_text

                # RAG 검색
                rag_context = ""
                rag_chunks_used = []
                if st.session_state.rag_enabled and not reused_preview_html:
                    rag_chunks_used = search_rag_chunks(
                        st.session_state.get("username", "guest"),
                        submitted_text,
                        top_k=RAG_TOP_K,
                    )
                    if rag_chunks_used:
                        rag_context = "\n\n".join(
                            f"[{c['filename']} / 청크{c['chunk_index']}]\n{c['text']}"
                            for c in rag_chunks_used
                        )

                user_text = f"""사용자 질문:
{submitted_text}

첨부 파일 내용:
{file_context if file_context else "첨부된 파일 없음"}
"""
                if rag_context:
                    user_text += f"""
RAG 문서 관련 내용 (가장 유사한 청크):
{rag_context}
"""

                if preview_mode:
                    user_text += DESIGN_PREVIEW_INSTRUCTION

                if do_search and search_plan.get("use_local"):
                    naver_results_map["local"] = naver_search(search_query, search_type="local", display=5)
                    user_text += f"""

네이버 장소 검색 결과:
{format_naver_search_results(naver_results_map['local'], search_type='local')}
"""

                if do_search and search_plan.get("use_naver_news"):
                    naver_results_map["news"] = naver_search(search_query, search_type="news", display=4)
                    user_text += f"""

네이버 뉴스 검색 결과:
{format_naver_search_results(naver_results_map['news'], search_type='news')}
"""

                if do_search and search_plan.get("use_naver_web"):
                    naver_results_map["web"] = naver_search(search_query, search_type="webkr", display=4)
                    user_text += f"""

네이버 웹문서 검색 결과:
{format_naver_search_results(naver_results_map['web'], search_type='webkr')}
"""

                if do_search and st.session_state.show_search_images and search_plan.get("wants_images"):
                    naver_results_map["image"] = naver_image_search(search_plan.get("image_search_query") or make_image_search_query(submitted_text), display=6)
                    user_text += f"""

네이버 이미지 검색 결과:
{format_image_search_results(naver_results_map['image'])}
"""

                user_content = [
                    {
                        "type": "input_text",
                        "text": user_text
                    }
                ]

                if image_inputs:
                    user_content.extend(image_inputs)

                usage_input_tokens = 0
                usage_output_tokens = 0

                if reused_preview_html:
                    # 이미 만든 시안을 다시 보여달라는 요청 → HTML을 다시 출력하지 않고 미리보기만 띄움
                    full_text = "직전 시안을 브라우저 미리보기로 띄웠어요. 아래에서 화면 폭을 바꿔 보거나 새 탭에서 열 수 있어요."
                    placeholder.markdown(full_text)
                elif do_search and search_plan.get("use_openai_web"):
                    full_text, openai_web_sources, (usage_input_tokens, usage_output_tokens) = run_openai_web_search(
                        model_name=active_model,
                        instructions=build_system_prompt(
                            st.session_state.answer_length,
                            current_agent_role,
                            extra_context=extra_system_context
                        ),
                        history_for_model=history_for_model,
                        user_content=user_content,
                        reasoning_effort=active_effort,
                    )
                    placeholder.markdown(full_text)
                elif is_reasoning_model(active_model):
                    # ── 추론 모델: 스피너 표시 후 완성된 응답 수신 ──
                    effort = active_effort
                    effort_label = {"low": "빠르게", "medium": "균형있게", "high": "깊게"}.get(effort, effort)
                    placeholder.markdown(f"🧠 **{effort_label} 생각하는 중...**")
                    _t0 = time.time()

                    # 히스토리를 chat completions 형식으로 변환
                    _chat_messages = [
                        {"role": "developer", "content": build_system_prompt(
                            st.session_state.answer_length, current_agent_role,
                            extra_context=extra_system_context
                        )}
                    ]
                    for msg in history_for_model:
                        role = msg.get("role", "user")
                        content = msg.get("content", "")
                        if isinstance(content, list):
                            # input_text → text 변환
                            converted = []
                            for part in content:
                                if isinstance(part, dict):
                                    if part.get("type") == "input_text":
                                        converted.append({"type": "text", "text": part.get("text", "")})
                                    elif part.get("type") == "input_image":
                                        converted.append(part)
                                    else:
                                        converted.append(part)
                                else:
                                    converted.append(part)
                            _chat_messages.append({"role": role, "content": converted})
                        else:
                            _chat_messages.append({"role": role, "content": content})

                    # 현재 사용자 메시지 변환
                    _user_content_chat = []
                    for part in user_content:
                        if isinstance(part, dict) and part.get("type") == "input_text":
                            _user_content_chat.append({"type": "text", "text": part.get("text", "")})
                        elif isinstance(part, dict) and part.get("type") == "input_image":
                            _user_content_chat.append(part)
                        else:
                            _user_content_chat.append(part)
                    _chat_messages.append({"role": "user", "content": _user_content_chat})

                    response = client.chat.completions.create(
                        model=active_model,
                        messages=_chat_messages,
                        reasoning_effort=effort,
                    )
                    elapsed = time.time() - _t0
                    full_text = response.choices[0].message.content or ""
                    try:
                        usage_input_tokens = response.usage.prompt_tokens or 0
                        usage_output_tokens = response.usage.completion_tokens or 0
                        usage_reasoning_tokens = getattr(
                            response.usage.completion_tokens_details, "reasoning_tokens", 0
                        ) or 0
                    except Exception:
                        pass
                    placeholder.markdown(full_text)
                    st.caption(f"🧠 추론 완료 ({elapsed:.1f}초) · 추론 토큰 {usage_reasoning_tokens:,}")
                else:
                    stream = client.responses.create(
                        **reasoning_kwargs(active_model, active_effort),
                        model=active_model,
                        input=[
                            {
                                "role": "system",
                                "content": build_system_prompt(
                                    st.session_state.answer_length,
                                    current_agent_role,
                            extra_context=extra_system_context
                                )
                            },
                            *history_for_model,
                            {"role": "user", "content": user_content}
                        ],
                        stream=True
                    )

                    if is_streaming_reasoning_model(active_model):
                        placeholder.markdown("🧠 **생각하는 중...**")

                    for event in stream:
                        if st.session_state.stop_generation:
                            full_text += "\n\n(사용자 요청으로 응답 생성을 중단했습니다.)"
                            break
                        if event.type == "response.output_text.delta":
                            full_text += event.delta
                            live_text = strip_code_blocks_for_display(full_text) if preview_mode else full_text
                            placeholder.markdown(live_text.replace(DETAILS_MARKER, "") + "▌")
                        elif event.type == "response.completed":
                            try:
                                usage_input_tokens = event.response.usage.input_tokens or 0
                                usage_output_tokens = event.response.usage.output_tokens or 0
                                usage_reasoning_tokens = getattr(
                                    event.response.usage.output_tokens_details, "reasoning_tokens", 0
                                ) or 0
                            except Exception:
                                pass
                            break

                    placeholder.markdown(full_text)

            if preview_mode and not reused_preview_html:
                placeholder.markdown(strip_code_blocks_for_display(full_text))
            elif not reused_preview_html:
                # 완료 후: 요약은 보이고 세부 내용은 접기
                placeholder.empty()
                with placeholder.container():
                    render_assistant_body(full_text)

        except Exception as e:
            full_text = f"오류가 발생했습니다: {e}"
            placeholder.error(full_text)
        finally:
            st.session_state.is_generating = False
            st.session_state.stop_generation = False

        # 미리보기 HTML 결정 (저장 전에 계산해 메시지에 함께 보관)
        preview_html, preview_blocks = None, {"html": "", "css": "", "js": ""}
        response_ok = not full_text.startswith("오류가 발생했습니다")
        if reused_preview_html:
            preview_html = reused_preview_html
        elif response_ok and (preview_mode or should_show_preview(submitted_text, full_text)):
            preview_html, preview_blocks = build_preview_html_from_response(full_text)

        saved_content, message_extra = full_text, {}
        if preview_mode and preview_html:
            # 시안 모드: 채팅에는 코드 대신 요약만, HTML은 별도 필드에 저장
            saved_content = strip_code_blocks_for_display(full_text)
            message_extra = {"preview_html": preview_html}

        messages.append({"role": "assistant", "content": saved_content, **message_extra})
        append_message(chat_id, "assistant", saved_content, extra=message_extra)

        has_usage = bool(usage_input_tokens or usage_output_tokens)
        if has_usage or do_search:
            info_label = "답변 정보 · 검색 요약" if do_search else "답변 정보 (토큰 · 비용)"
            with st.expander(info_label, expanded=False, icon=":material/info:"):
                if has_usage:
                    st.markdown(
                        "<div class='usage-line'>"
                        f"모델 {html.escape(MODEL_SHORT_LABELS.get(active_model, active_model))} · "
                        f"{calc_usage_display(active_model, usage_input_tokens, usage_output_tokens, usage_reasoning_tokens)}"
                        "</div>",
                        unsafe_allow_html=True
                    )
                if do_search:
                    st.markdown(
                        format_search_summary(search_plan, naver_results_map, openai_web_sources),
                        unsafe_allow_html=True
                    )

        if rag_chunks_used:
            with st.expander(f"📚 RAG 참조 청크 {len(rag_chunks_used)}개", expanded=False):
                for c in rag_chunks_used:
                    st.markdown(f"**{c['filename']} / 청크 {c['chunk_index']}** (유사도: {c.get('score', 0):.3f})")
                    st.caption(c["text"][:300] + ("…" if len(c["text"]) > 300 else ""))

        if generated_images:
            render_generated_images(generated_images)

        if naver_results_map["local"]:
            with st.expander("네이버 장소 검색 결과 보기", expanded=False):
                render_naver_search_results(naver_results_map["local"], search_type="local")

        if naver_results_map["news"]:
            with st.expander("네이버 뉴스 검색 결과 보기", expanded=False):
                render_naver_search_results(naver_results_map["news"], search_type="news")

        if naver_results_map["web"]:
            with st.expander("네이버 웹문서 검색 결과 보기", expanded=False):
                render_naver_search_results(naver_results_map["web"], search_type="webkr")

        valid_image_results = get_valid_image_results(naver_results_map["image"])
        if valid_image_results:
            with st.expander("관련 이미지 보기", expanded=False):
                render_image_results(valid_image_results)

        if openai_web_sources and st.session_state.show_web_sources:
            with st.expander("OpenAI 웹검색 출처 보기", expanded=False):
                render_openai_web_sources(openai_web_sources)

        result_df = try_build_result_dataframe(full_text)
        st.session_state.last_result_df = result_df

        if result_df is not None and not result_df.empty:
            st.subheader("📊 AI 결과 표")
            st.dataframe(result_df, use_container_width=True)

            result_excel = dataframe_to_excel_bytes(result_df, sheet_name="ai_result")
            st.download_button(
                label="📥 AI 결과 Excel 다운로드",
                data=result_excel,
                file_name="ai_result.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key=f"download_ai_excel_{st.session_state.current_chat_id}"
            )

        st.session_state.last_preview_html = None
        st.session_state.last_preview_blocks = {"html": "", "css": "", "js": ""}

        if preview_html:
            panel_mode = "preview" if preview_mode else "code"
            st.session_state.last_preview_html = preview_html
            st.session_state.last_preview_blocks = preview_blocks
            st.session_state.last_preview_mode = panel_mode

            if route.get("wants_pdf"):
                with st.spinner("📄 PDF 파일 만드는 중..."):
                    build_preview_pdf(preview_html)

            render_preview_panel(
                preview_html,
                preview_blocks,
                key_prefix=f"chat_{chat_id}_live",
                mode=panel_mode,
            )
        elif preview_mode and response_ok:
            st.info("보여드릴 시안이 아직 없어요. 어떤 화면을 원하는지 알려 주시면 시안을 만들어 미리보기로 띄울게요.")
        elif "```css" in full_text.lower() and "```html" not in full_text.lower():
            st.info("CSS 코드만 있어서 미리보기는 생략했습니다. HTML 코드까지 같이 있으면 바로 렌더됩니다.")

    if not is_empty_chat:
        stop_button_slot.empty()

# ---------------------------------
# 사이드바 (대화 처리 후 그려서 새 대화·제목이 바로 반영)
# ---------------------------------
render_sidebar()
