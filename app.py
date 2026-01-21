# app.py — WOW Agentic AI Workspace (single-file Streamlit)
# Deploy on Hugging Face Spaces with: agents.yaml, SKILL.md, requirements.txt
# Supports: OpenAI, Gemini, Anthropic, Grok (xAI OpenAI-compatible)

import os
import re
import io
import time
import json
import random
from dataclasses import dataclass
from typing import Optional, Dict, Any, List, Tuple

import streamlit as st
import pandas as pd
import altair as alt
import yaml

from pypdf import PdfReader
from PIL import Image


# =========================================================
# i18n
# =========================================================
TEXT = {
    "en": {
        "app_title": "WOW Agentic AI Workspace",
        "dashboard": "Dashboard",
        "agent_studio": "Agent Studio",
        "doc_intel": "Document Intelligence",
        "files": "Files (agents.yaml / SKILL.md)",
        "theme": "Theme",
        "dark_mode": "Dark mode",
        "language": "Language",
        "painter_style": "Painter style",
        "jackpot": "Jackpot (Random)",
        "api_keys": "API Keys",
        "detected": "Detected in environment (hidden)",
        "enter_key": "Enter key (stored only for this session)",
        "model": "Model",
        "max_tokens": "Max tokens",
        "prompt": "Prompt",
        "run": "Run",
        "output": "Output",
        "edit_output": "Edit output for next step",
        "view_mode": "View mode",
        "text": "Text",
        "markdown": "Markdown",
        "download": "Download",
        "upload": "Upload",
        "standardized": "Standardized",
        "run_pipeline": "Run agents one by one",
        "add_step": "Add step",
        "reset_run": "Reset run",
        "validate": "Validate",
        "repair_ai": "AI Repair",
        "standardize_now": "Standardize now",
        "status": "Status",
        "ready": "Ready",
        "missing": "Missing",
        "runs": "Runs",
        "avg_latency": "Avg latency (s)",
        "agents": "Agents",
        "api_readiness": "API readiness",
        "timeline": "Live run timeline",
        "live_log": "Live run log",
        "provider": "Provider",
        "tokens_total": "Total tokens",
        "tokens_prompt": "Prompt tokens",
        "tokens_completion": "Completion tokens",
        "mode": "Mode",
        "paste_text": "Paste text",
        "upload_file": "Upload file",
        "input": "Input",
        "result": "Result (editable)",
        "download_md": "Download .md",
        "download_txt": "Download .txt",
        "agent": "Agent",
        "processing_agent_model": "Processing agent + model",
        "uploaded_detected": "Detected",
        "extracted_input": "Extracted/Prepared input",
        "errors": "Errors",
        "valid_standard": "Valid standard agents.yaml",
        "invalid_standard": "Invalid agents.yaml (standard).",
        "yaml_editor": "agents.yaml editor",
        "skill_editor": "SKILL.md editor",
        "navigation": "Navigation",
        "collapsed_hint": "Input source: previous step output + optional instruction (or prompt for step 1).",
        "step": "Step",
        "completed_in": "Completed in",
        "failed": "Failed",
        "no_data": "No data yet.",
        "run_some_agents": "Run some agents to populate metrics.",
        "model_distribution": "Model distribution",
        "provider_distribution": "Provider distribution",
        "token_trends": "Token/Run trends (session)",
        "latency_trend": "Latency trend (session)",
        "session_only": "Session-only (not persisted)",
        "file_note": "Upload/edit/download. Non-standard uploads are transformed into standard schema automatically.",
        "optional_instruction": "Optional instruction for this step (appended to previous output):",
        "step_prompt_help": "If you fill this, it will be appended as an instruction for the step (except step 1 uses it as main input).",
    },
    "tc": {
        "app_title": "WOW 智能體 AI 工作區",
        "dashboard": "儀表板",
        "agent_studio": "智能體工作室",
        "doc_intel": "文件智能",
        "files": "檔案（agents.yaml / SKILL.md）",
        "theme": "主題",
        "dark_mode": "深色模式",
        "language": "語言",
        "painter_style": "畫家風格",
        "jackpot": "Jackpot（隨機）",
        "api_keys": "API 金鑰",
        "detected": "已從環境偵測（隱藏）",
        "enter_key": "輸入金鑰（僅本次 Session 暫存）",
        "model": "模型",
        "max_tokens": "最大 tokens",
        "prompt": "提示詞",
        "run": "執行",
        "output": "輸出",
        "edit_output": "編輯輸出作為下一步輸入",
        "view_mode": "檢視模式",
        "text": "文字",
        "markdown": "Markdown",
        "download": "下載",
        "upload": "上傳",
        "standardized": "已標準化",
        "run_pipeline": "逐一執行智能體",
        "add_step": "新增步驟",
        "reset_run": "重置執行",
        "validate": "驗證",
        "repair_ai": "AI 修復",
        "standardize_now": "立即標準化",
        "status": "狀態",
        "ready": "可用",
        "missing": "缺少",
        "runs": "執行次數",
        "avg_latency": "平均延遲 (秒)",
        "agents": "智能體",
        "api_readiness": "API 就緒狀態",
        "timeline": "即時執行時間線",
        "live_log": "即時執行紀錄",
        "provider": "供應商",
        "tokens_total": "總 tokens",
        "tokens_prompt": "Prompt tokens",
        "tokens_completion": "Completion tokens",
        "mode": "模式",
        "paste_text": "貼上文字",
        "upload_file": "上傳檔案",
        "input": "輸入",
        "result": "結果（可編輯）",
        "download_md": "下載 .md",
        "download_txt": "下載 .txt",
        "agent": "智能體",
        "processing_agent_model": "處理智能體 + 模型",
        "uploaded_detected": "偵測",
        "extracted_input": "抽取/準備後輸入",
        "errors": "錯誤",
        "valid_standard": "agents.yaml 符合標準",
        "invalid_standard": "agents.yaml 不符合標準",
        "yaml_editor": "agents.yaml 編輯器",
        "skill_editor": "SKILL.md 編輯器",
        "navigation": "導覽",
        "collapsed_hint": "輸入來源：前一步輸出 + 可選指令（或第 1 步為提示詞本身）。",
        "step": "步驟",
        "completed_in": "完成於",
        "failed": "失敗",
        "no_data": "尚無資料。",
        "run_some_agents": "請先執行一些智能體以產生指標。",
        "model_distribution": "模型分佈",
        "provider_distribution": "供應商分佈",
        "token_trends": "Token/Run 趨勢（本次 Session）",
        "latency_trend": "延遲趨勢（本次 Session）",
        "session_only": "僅本次 Session（不會永久保存）",
        "file_note": "可上傳/編輯/下載。非標準 YAML 會自動轉為標準結構。",
        "optional_instruction": "本步驟可選指令（會附加到前一步輸出後）：",
        "step_prompt_help": "若填寫：第 1 步作為主要輸入，其餘步驟會附加成指令。",
    },
}


def t(key: str) -> str:
    lang = st.session_state.get("lang", "en")
    return TEXT.get(lang, TEXT["en"]).get(key, key)


# =========================================================
# Painter themes (20) + WOW CSS
# =========================================================
PAINTERS = [
    "van_gogh", "monet", "da_vinci", "pollock", "frida_kahlo",
    "rembrandt", "picasso", "michelangelo", "andy_warhol", "hokusai",
    "klimt", "dali", "cezanne", "degas", "gauguin",
    "renoir", "rothko", "okeeffe", "basquiat", "escher"
]

THEMES = {
    "van_gogh": {"bg1": "#f7f7f7", "bg2": "#a8dadc", "text": "#1b2a41", "primary": "#3A7CA5", "secondary": "#1C3A5A",
                 "overlay": "repeating-linear-gradient(45deg, rgba(255,255,255,0.06) 0px, rgba(255,255,255,0.06) 1px, transparent 1px, transparent 6px)"},
    "monet": {"bg1": "#9BB5B2", "bg2": "#E4D197", "text": "#2b2b2b", "primary": "#8C6B61", "secondary": "#9BB5B2",
              "overlay": "repeating-linear-gradient(135deg, rgba(0,0,0,0.05) 0px, rgba(0,0,0,0.05) 1px, transparent 1px, transparent 6px)"},
    "da_vinci": {"bg1": "#E0D7C7", "bg2": "#A8987E", "text": "#2c221b", "primary": "#6B5A4E", "secondary": "#C9B99E",
                 "overlay": "linear-gradient(to bottom, rgba(0,0,0,0.05), rgba(0,0,0,0.12))"},
    "pollock": {"bg1": "#101010", "bg2": "#3a3a3a", "text": "#efefef", "primary": "#7a7a7a", "secondary": "#2a2a2a",
                "overlay": "radial-gradient(circle at 20% 10%, rgba(255,255,255,0.05), transparent 40%), radial-gradient(circle at 80% 60%, rgba(255,255,255,0.04), transparent 45%)"},
    "frida_kahlo": {"bg1": "#8C2B4E", "bg2": "#F2A36B", "text": "#12080d", "primary": "#F2A36B", "secondary": "#8C2B4E",
                    "overlay": "none"},
    "rembrandt": {"bg1": "#2a1f1b", "bg2": "#6B5A4E", "text": "#f3eadb", "primary": "#A08A7C", "secondary": "#6B5A4E",
                  "overlay": "linear-gradient(to top, rgba(0,0,0,0.08), rgba(0,0,0,0.15))"},
    "picasso": {"bg1": "#45277F", "bg2": "#E0646D", "text": "#f7f3e8", "primary": "#A83F72", "secondary": "#E0646D",
                "overlay": "none"},
    "michelangelo": {"bg1": "#F8F4EA", "bg2": "#9C7F6D", "text": "#2a201a", "primary": "#D4B89F", "secondary": "#9C7F6D",
                     "overlay": "repeating-linear-gradient(-45deg, rgba(255,255,255,0.06) 0px, rgba(255,255,255,0.06) 1px, transparent 1px, transparent 7px)"},
    "andy_warhol": {"bg1": "#FF00FF", "bg2": "#00FFFF", "text": "#111111", "primary": "#FFFF00", "secondary": "#FF00FF",
                    "overlay": "none"},
    "hokusai": {"bg1": "#0A2463", "bg2": "#3E92CC", "text": "#0A2463", "primary": "#3E92CC", "secondary": "#0A2463",
                "overlay": "radial-gradient(ellipse at top left, rgba(255,255,255,0.08) 0%, transparent 60%)"},
    "klimt": {"bg1": "#8D6B2D", "bg2": "#F7DC6F", "text": "#201707", "primary": "#D4AF37", "secondary": "#8D6B2D",
              "overlay": "repeating-radial-gradient(circle at center, rgba(255,215,0,0.10) 0px, rgba(255,215,0,0.10) 1px, transparent 1px, transparent 10px)"},
    "dali": {"bg1": "#1E0F21", "bg2": "#B8A3A7", "text": "#f6efe7", "primary": "#5C2A4F", "secondary": "#B8A3A7",
             "overlay": "none"},
    "cezanne": {"bg1": "#A8DADC", "bg2": "#456262", "text": "#102022", "primary": "#6D9F9F", "secondary": "#A8DADC",
                "overlay": "none"},
    "degas": {"bg1": "#F8F8F8", "bg2": "#B8B8B8", "text": "#222222", "primary": "#D8D8D8", "secondary": "#F8F8F8",
              "overlay": "linear-gradient(to top, rgba(255,255,255,0.18), transparent)"},
    "gauguin": {"bg1": "#4A192C", "bg2": "#D4B89F", "text": "#f3eadb", "primary": "#9F4F2E", "secondary": "#4A192C",
                "overlay": "none"},
    "renoir": {"bg1": "#FFDAB9", "bg2": "#FFA07A", "text": "#2a201a", "primary": "#FFC0CB", "secondary": "#FFDAB9",
               "overlay": "none"},
    "rothko": {"bg1": "#800000", "bg2": "#FF0000", "text": "#ffffff", "primary": "#C00000", "secondary": "#800000",
               "overlay": "none"},
    "okeeffe": {"bg1": "#F5F5DC", "bg2": "#C0C0A8", "text": "#2a201a", "primary": "#D3D3C0", "secondary": "#F5F5DC",
                "overlay": "radial-gradient(circle at center, rgba(0,0,0,0.03), rgba(0,0,0,0.06))"},
    "basquiat": {"bg1": "#0e0e0e", "bg2": "#303030", "text": "#FFD700", "primary": "#FFD700", "secondary": "#303030",
                 "overlay": "repeating-linear-gradient(90deg, rgba(255,255,255,0.04) 0px, rgba(255,255,255,0.04) 1px, transparent 1px, transparent 5px), repeating-linear-gradient(0deg, rgba(255,255,255,0.04) 0px, rgba(255,255,255,0.04) 1px, transparent 1px, transparent 5px)"},
    "escher": {"bg1": "#808080", "bg2": "#E0E0E0", "text": "#1f1f1f", "primary": "#C0C0C0", "secondary": "#808080",
               "overlay": "linear-gradient(45deg, rgba(255,255,255,0.10) 25%, transparent 25%, transparent 75%, rgba(255,255,255,0.10) 75%, rgba(255,255,255,0.10) 100%), linear-gradient(-45deg, rgba(255,255,255,0.10) 25%, transparent 25%, transparent 75%, rgba(255,255,255,0.10) 75%, rgba(255,255,255,0.10) 100%)"},
}


def random_painter() -> str:
    return random.choice(PAINTERS)


def inject_css(style_key: str, dark: bool) -> str:
    ttheme = THEMES.get(style_key, THEMES["van_gogh"])
    glass_alpha = 0.10 if dark else 0.22
    border_alpha = 0.14 if dark else 0.25
    shadow_alpha = 0.35 if dark else 0.12
    overlay_opacity = 0.70 if dark else 0.55
    base_text = ttheme["text"]

    return f"""
    <style>
      :root {{
        --wow-bg1: {ttheme['bg1']};
        --wow-bg2: {ttheme['bg2']};
        --wow-text: {base_text};
        --wow-primary: {ttheme['primary']};
        --wow-secondary: {ttheme['secondary']};
        --wow-overlay: {ttheme['overlay']};
        --wow-glass: rgba(255,255,255,{glass_alpha});
        --wow-glass-border: rgba(255,255,255,{border_alpha});
        --wow-shadow: rgba(0,0,0,{shadow_alpha});
      }}

      .stApp {{
        background: linear-gradient(135deg, var(--wow-bg1), var(--wow-bg2)) !important;
        color: var(--wow-text) !important;
      }}

      .stApp:before {{
        content: "";
        position: fixed; inset: 0;
        pointer-events: none;
        background-image: var(--wow-overlay);
        opacity: {overlay_opacity};
        z-index: 0;
      }}

      /* Sidebar and blocks as glass panels */
      [data-testid="stVerticalBlockBorderWrapper"], section[data-testid="stSidebar"] > div {{
        background: var(--wow-glass) !important;
        border: 1px solid var(--wow-glass-border) !important;
        box-shadow: 0 12px 30px var(--wow-shadow) !important;
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border-radius: 16px;
        position: relative;
        z-index: 1;
      }}

      /* Make main container float above overlay */
      [data-testid="stAppViewContainer"] > .main {{
        position: relative;
        z-index: 1;
      }}

      /* WOW badges */
      .wow-badge {{
        display:inline-flex;
        align-items:center;
        gap:8px;
        padding: 6px 10px;
        border-radius: 999px;
        border: 1px solid var(--wow-glass-border);
        background: rgba(0,0,0,{0.20 if dark else 0.06});
        font-size: 12px;
        line-height: 1;
      }}

      .wow-dot {{
        width: 10px; height: 10px;
        border-radius: 999px;
        display:inline-block;
        animation: pulse 1.4s infinite;
      }}
      @keyframes pulse {{
        0% {{ transform: scale(1); opacity: .65; }}
        50% {{ transform: scale(1.22); opacity: 1; }}
        100% {{ transform: scale(1); opacity: .65; }}
      }}

      /* Links and accents */
      a, a:visited {{ color: var(--wow-primary) !important; }}
      .stButton > button {{
        border-radius: 12px !important;
      }}
      .stDownloadButton > button {{
        border-radius: 12px !important;
      }}

      /* Make metrics look tighter */
      [data-testid="stMetricValue"] {{
        color: var(--wow-text) !important;
      }}
      [data-testid="stMetricLabel"] {{
        color: rgba(0,0,0,{0.65 if not dark else 0.60}) !important;
      }}
    </style>
    """


# =========================================================
# Providers & API keys
# =========================================================
@dataclass
class ProviderKeys:
    openai: Optional[str] = None
    gemini: Optional[str] = None
    anthropic: Optional[str] = None
    grok: Optional[str] = None


def load_env_keys() -> ProviderKeys:
    return ProviderKeys(
        openai=os.getenv("OPENAI_API_KEY"),
        gemini=os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY"),
        anthropic=os.getenv("ANTHROPIC_API_KEY"),
        grok=os.getenv("GROK_API_KEY") or os.getenv("XAI_API_KEY"),
    )


def infer_provider(model: str) -> str:
    m = (model or "").lower()
    if m.startswith("gpt-"):
        return "openai"
    if m.startswith("gemini-"):
        return "gemini"
    if m.startswith("claude-"):
        return "anthropic"
    if m.startswith("grok-"):
        return "grok"
    return "openai"


def _normalize_usage(provider: str, usage_obj: Any) -> Dict[str, Optional[int]]:
    """
    Return {prompt_tokens, completion_tokens, total_tokens} if possible.
    """
    out = {"prompt_tokens": None, "completion_tokens": None, "total_tokens": None}
    if usage_obj is None:
        return out

    # OpenAI style: usage.prompt_tokens, usage.completion_tokens, usage.total_tokens
    try:
        if hasattr(usage_obj, "prompt_tokens") or isinstance(usage_obj, dict):
            d = usage_obj if isinstance(usage_obj, dict) else usage_obj.__dict__
            out["prompt_tokens"] = d.get("prompt_tokens")
            out["completion_tokens"] = d.get("completion_tokens")
            out["total_tokens"] = d.get("total_tokens") or (
                (d.get("prompt_tokens") or 0) + (d.get("completion_tokens") or 0)
                if d.get("prompt_tokens") is not None and d.get("completion_tokens") is not None
                else None
            )
            return out
    except Exception:
        pass

    # Anthropic: usage.input_tokens, usage.output_tokens
    try:
        if hasattr(usage_obj, "input_tokens") or isinstance(usage_obj, dict):
            d = usage_obj if isinstance(usage_obj, dict) else usage_obj.__dict__
            inp = d.get("input_tokens")
            outp = d.get("output_tokens")
            out["prompt_tokens"] = inp
            out["completion_tokens"] = outp
            if inp is not None and outp is not None:
                out["total_tokens"] = inp + outp
            return out
    except Exception:
        pass

    # Gemini usage_metadata may vary; best-effort
    try:
        if isinstance(usage_obj, dict):
            # Some SDK versions use keys like "prompt_token_count", "candidates_token_count", "total_token_count"
            out["prompt_tokens"] = usage_obj.get("prompt_token_count") or usage_obj.get("promptTokenCount")
            out["completion_tokens"] = usage_obj.get("candidates_token_count") or usage_obj.get("candidatesTokenCount")
            out["total_tokens"] = usage_obj.get("total_token_count") or usage_obj.get("totalTokenCount")
            return out
        # If it's an object with attributes:
        d = usage_obj.__dict__
        out["prompt_tokens"] = d.get("prompt_token_count") or d.get("promptTokenCount")
        out["completion_tokens"] = d.get("candidates_token_count") or d.get("candidatesTokenCount")
        out["total_tokens"] = d.get("total_token_count") or d.get("totalTokenCount")
        return out
    except Exception:
        return out


def call_llm(
    provider: str,
    model: str,
    system: str,
    user: str,
    max_tokens: int,
    temperature: float,
    keys: Dict[str, str],
) -> Dict[str, Any]:
    provider = provider or "auto"
    if provider == "auto":
        provider = infer_provider(model)

    if provider == "openai":
        from openai import OpenAI
        client = OpenAI(api_key=keys.get("openai"))
        r = client.chat.completions.create(
            model=model,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        usage = getattr(r, "usage", None)
        return {"text": r.choices[0].message.content, "usage": usage, "provider": provider}

    if provider == "grok":
        # xAI provides an OpenAI-compatible API endpoint
        from openai import OpenAI
        client = OpenAI(api_key=keys.get("grok"), base_url="https://api.x.ai/v1")
        r = client.chat.completions.create(
            model=model,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        usage = getattr(r, "usage", None)
        return {"text": r.choices[0].message.content, "usage": usage, "provider": provider}

    if provider == "anthropic":
        from anthropic import Anthropic
        client = Anthropic(api_key=keys.get("anthropic"))
        msg = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        text = "".join([b.text for b in msg.content if hasattr(b, "text")])
        usage = getattr(msg, "usage", None)
        return {"text": text, "usage": usage, "provider": provider}

    if provider == "gemini":
        from google import genai
        client = genai.Client(api_key=keys.get("gemini"))
        prompt = f"[SYSTEM]\n{system}\n\n[USER]\n{user}"
        r = client.models.generate_content(
            model=model,
            contents=prompt,
            config={"temperature": temperature, "max_output_tokens": max_tokens},
        )
        usage = getattr(r, "usage_metadata", None)
        return {"text": r.text or "", "usage": usage, "provider": provider}

    raise ValueError(f"Unsupported provider: {provider}")


# =========================================================
# YAML tools: standardize + validate
# =========================================================
STANDARD_SCHEMA = "standard-agents/1.0"


def _slug(s: str) -> str:
    s = (s or "").strip().lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s or "agent"


def parse_yaml(text: str) -> Any:
    return yaml.safe_load(text) if text and text.strip() else None


def dump_yaml(obj: Any) -> str:
    return yaml.safe_dump(obj, sort_keys=False, allow_unicode=True)


def is_standard_agents_yaml(obj: Any) -> bool:
    return isinstance(obj, dict) and obj.get("schema") == STANDARD_SCHEMA and isinstance(obj.get("agents"), list)


def standardize_agents_yaml(obj: Any) -> Dict[str, Any]:
    """
    Accepts many shapes and produces standard schema:
      version: 1
      schema: standard-agents/1.0
      defaults: {max_tokens, temperature, output_format}
      agents: [ ... ]
    """
    defaults = {"max_tokens": 12000, "temperature": 0.4, "output_format": "markdown"}

    def norm_agent(a: Dict[str, Any]) -> Dict[str, Any]:
        agent_id = a.get("id") or _slug(a.get("name_en") or a.get("name") or a.get("title") or "agent")
        return {
            "id": agent_id,
            "name_en": a.get("name_en") or a.get("name") or agent_id,
            "name_tc": a.get("name_tc") or a.get("name_zh") or a.get("name_cn") or a.get("name") or agent_id,
            "description_en": a.get("description_en") or a.get("description") or "",
            "description_tc": a.get("description_tc") or a.get("description_zh") or "",
            "provider": a.get("provider") or "auto",
            "model": a.get("model") or "gpt-4o-mini",
            "temperature": float(a.get("temperature", defaults["temperature"])),
            "max_tokens": int(a.get("max_tokens", defaults["max_tokens"])),
            "system_prompt": a.get("system_prompt") or a.get("system") or a.get("prompt") or "",
            "tools": a.get("tools") or [],
        }

    agents: List[Dict[str, Any]] = []

    if obj is None:
        return {"version": 1, "schema": STANDARD_SCHEMA, "defaults": defaults, "agents": []}

    if isinstance(obj, dict) and "agents" in obj and isinstance(obj["agents"], list):
        defaults_in = obj.get("defaults") if isinstance(obj.get("defaults"), dict) else {}
        defaults.update({k: defaults_in.get(k, defaults[k]) for k in defaults})
        agents = [norm_agent(x if isinstance(x, dict) else {"name": str(x)}) for x in obj["agents"]]

    elif isinstance(obj, list):
        agents = [norm_agent(x if isinstance(x, dict) else {"name": str(x)}) for x in obj]

    elif isinstance(obj, dict) and obj and all(isinstance(v, dict) for v in obj.values()):
        # dict keyed by id
        for k, v in obj.items():
            v2 = dict(v)
            v2.setdefault("id", _slug(k))
            agents.append(norm_agent(v2))

    elif isinstance(obj, dict):
        agents = [norm_agent(obj)]

    else:
        agents = [norm_agent({"name": "imported-agent", "system_prompt": str(obj)})]

    # de-dup ids
    seen = set()
    out_agents = []
    for a in agents:
        base = a["id"]
        i = 2
        while a["id"] in seen:
            a["id"] = f"{base}-{i}"
            i += 1
        seen.add(a["id"])
        out_agents.append(a)

    return {"version": 1, "schema": STANDARD_SCHEMA, "defaults": defaults, "agents": out_agents}


def validate_standard_agents_yaml(obj: Dict[str, Any]) -> Tuple[bool, List[str]]:
    errors = []
    if not is_standard_agents_yaml(obj):
        errors.append("Not a standard agents.yaml: missing schema/agents.")
        return False, errors
    for i, a in enumerate(obj["agents"]):
        for key in ["id", "name_en", "name_tc", "provider", "model", "system_prompt", "max_tokens", "temperature", "tools"]:
            if key not in a:
                errors.append(f"agents[{i}] missing key: {key}")
    return (len(errors) == 0), errors


# =========================================================
# Engine
# =========================================================
def run_agent(agent: Dict[str, Any], user_input: str, keys: Dict[str, str], overrides: Dict[str, Any]) -> Dict[str, Any]:
    provider = overrides.get("provider", agent.get("provider", "auto"))
    model = overrides.get("model", agent.get("model"))
    max_tokens = int(overrides.get("max_tokens", agent.get("max_tokens", 12000)))
    temperature = float(overrides.get("temperature", agent.get("temperature", 0.4)))
    system = agent.get("system_prompt", "")

    t0 = time.time()
    resp = call_llm(
        provider=provider,
        model=model,
        system=system,
        user=user_input,
        max_tokens=max_tokens,
        temperature=temperature,
        keys=keys,
    )
    dt = time.time() - t0
    usage_norm = _normalize_usage(resp.get("provider", provider), resp.get("usage"))
    return {
        "text": resp["text"],
        "provider": resp.get("provider", provider),
        "model": model,
        "latency_s": dt,
        "usage": usage_norm,
    }


# =========================================================
# Document Intelligence: extract
# =========================================================
def extract_from_upload(uploaded) -> Tuple[str, Optional[str]]:
    """
    Returns (text, kind) where kind is 'text'|'pdf'|'image'
    """
    if uploaded is None:
        return "", None
    name = (uploaded.name or "").lower()
    data = uploaded.getvalue()

    if name.endswith(".txt") or name.endswith(".md"):
        return data.decode("utf-8", errors="ignore"), "text"

    if name.endswith(".pdf"):
        reader = PdfReader(io.BytesIO(data))
        pages = []
        for p in reader.pages:
            pages.append(p.extract_text() or "")
        return "\n\n".join(pages).strip(), "pdf"

    if name.endswith(".png") or name.endswith(".jpg") or name.endswith(".jpeg"):
        img = Image.open(io.BytesIO(data))
        return (
            f"[IMAGE UPLOADED]\nsize={img.size}\nmode={img.mode}\n"
            f"Hint: use a vision-capable model to describe/extract text.\n",
            "image"
        )

    return data.decode("utf-8", errors="ignore"), "text"


# =========================================================
# Streamlit app init
# =========================================================
st.set_page_config(page_title="WOW Agentic AI Workspace", layout="wide")

# Session defaults
if "lang" not in st.session_state:
    st.session_state.lang = "en"
if "dark" not in st.session_state:
    st.session_state.dark = False
if "painter" not in st.session_state:
    st.session_state.painter = "van_gogh"
if "run_log" not in st.session_state:
    st.session_state.run_log = []  # list of dict
if "pipeline" not in st.session_state:
    st.session_state.pipeline = []  # step dicts
if "agents_yaml_text" not in st.session_state:
    try:
        with open("agents.yaml", "r", encoding="utf-8") as f:
            st.session_state.agents_yaml_text = f.read()
    except Exception:
        st.session_state.agents_yaml_text = "version: 1\nschema: standard-agents/1.0\ndefaults: {max_tokens: 12000, temperature: 0.4, output_format: markdown}\nagents: []\n"
if "skill_md_text" not in st.session_state:
    try:
        with open("SKILL.md", "r", encoding="utf-8") as f:
            st.session_state.skill_md_text = f.read()
    except Exception:
        st.session_state.skill_md_text = "# SKILL.md\n\nMissing file. Please upload.\n"

# Apply painter WOW CSS
st.markdown(inject_css(st.session_state.painter, st.session_state.dark), unsafe_allow_html=True)

# Load + standardize agents.yaml in memory
raw_agents_obj = parse_yaml(st.session_state.agents_yaml_text)
agents_obj = standardize_agents_yaml(raw_agents_obj)
agents_ok, agents_errs = validate_standard_agents_yaml(agents_obj)
agents = agents_obj.get("agents", [])
defaults = agents_obj.get("defaults", {"max_tokens": 12000, "temperature": 0.4, "output_format": "markdown"})
agent_id_to_agent = {a["id"]: a for a in agents}

# Model list (as requested + a few common Anthropic)
MODEL_CHOICES = [
    "gpt-4o-mini", "gpt-4.1-mini",
    "gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-3-pro-preview",
    "claude-3-5-sonnet-latest", "claude-3-5-haiku-latest",
    "grok-4-fast-reasoning", "grok-3-mini",
]

# =========================================================
# Sidebar: settings + keys + navigation
# =========================================================
env = load_env_keys()

with st.sidebar:
    st.markdown(f"### {t('app_title')}")
    st.caption("Streamlit • Hugging Face Spaces • Multi-provider")
    st.caption(t("session_only"))

    st.session_state.lang = st.selectbox(t("language"), ["en", "tc"], index=0 if st.session_state.lang == "en" else 1)
    st.session_state.dark = st.toggle(t("dark_mode"), value=st.session_state.dark)

    colA, colB = st.columns([3, 2])
    with colA:
        st.session_state.painter = st.selectbox(t("painter_style"), PAINTERS, index=PAINTERS.index(st.session_state.painter))
    with colB:
        if st.button(t("jackpot"), use_container_width=True):
            st.session_state.painter = random_painter()
            st.rerun()

    st.markdown("---")
    st.markdown(f"### {t('api_keys')}")

    # If env key exists, do not reveal it; just show "Detected"
    if env.openai:
        st.markdown(f"<span class='wow-badge'><span class='wow-dot' style='background:#22c55e'></span>OPENAI: {t('detected')}</span>", unsafe_allow_html=True)
        openai_key = env.openai
    else:
        openai_key = st.text_input("OPENAI_API_KEY", type="password", placeholder=t("enter_key"))

    if env.gemini:
        st.markdown(f"<span class='wow-badge'><span class='wow-dot' style='background:#22c55e'></span>GEMINI: {t('detected')}</span>", unsafe_allow_html=True)
        gemini_key = env.gemini
    else:
        gemini_key = st.text_input("GEMINI_API_KEY (or GOOGLE_API_KEY)", type="password", placeholder=t("enter_key"))

    if env.anthropic:
        st.markdown(f"<span class='wow-badge'><span class='wow-dot' style='background:#22c55e'></span>ANTHROPIC: {t('detected')}</span>", unsafe_allow_html=True)
        anthropic_key = env.anthropic
    else:
        anthropic_key = st.text_input("ANTHROPIC_API_KEY", type="password", placeholder=t("enter_key"))

    if env.grok:
        st.markdown(f"<span class='wow-badge'><span class='wow-dot' style='background:#22c55e'></span>GROK: {t('detected')}</span>", unsafe_allow_html=True)
        grok_key = env.grok
    else:
        grok_key = st.text_input("GROK_API_KEY / XAI_API_KEY", type="password", placeholder=t("enter_key"))

    st.markdown("---")
    page = st.radio(t("navigation"), [t("dashboard"), t("agent_studio"), t("doc_intel"), t("files")])

keys = {"openai": openai_key, "gemini": gemini_key, "anthropic": anthropic_key, "grok": grok_key}


# =========================================================
# WOW Status Row (indicators)
# =========================================================
def key_ready(k: str) -> bool:
    v = keys.get(k)
    return bool(v and str(v).strip())


api_ready = {"OPENAI": key_ready("openai"), "GEMINI": key_ready("gemini"), "ANTHROPIC": key_ready("anthropic"), "GROK": key_ready("grok")}
run_count = len(st.session_state.run_log)
avg_latency = (sum(x.get("latency_s", 0) for x in st.session_state.run_log) / run_count) if run_count else 0.0
last_ts = st.session_state.run_log[-1]["ts"] if run_count else None

top = st.container()
with top:
    c1, c2, c3, c4, c5, c6 = st.columns([2.6, 1.2, 1.2, 1.2, 1.2, 2.6])
    with c1:
        st.markdown(f"<div class='wow-badge'><b>{t('app_title')}</b> • {st.session_state.painter}</div>", unsafe_allow_html=True)
    with c2:
        st.metric(t("runs"), run_count)
    with c3:
        st.metric(t("avg_latency"), f"{avg_latency:.2f}")
    with c4:
        st.metric(t("agents"), len(agents))
    with c5:
        st.metric("Last run", last_ts or "—")
    with c6:
        st.write(t("api_readiness"))
        st.markdown(
            " ".join([
                f"<span class='wow-badge'><span class='wow-dot' style='background:{'#22c55e' if ok else '#ef4444'}'></span>{name}</span>"
                for name, ok in api_ready.items()
            ]),
            unsafe_allow_html=True
        )

st.markdown("")


# =========================================================
# Dashboard (WOW charts + timeline)
# =========================================================
if page == t("dashboard"):
    st.subheader(t("dashboard"))

    df = pd.DataFrame(st.session_state.run_log) if st.session_state.run_log else pd.DataFrame(
        columns=["ts", "agent_id", "model", "provider", "latency_s", "prompt_tokens", "completion_tokens", "total_tokens"]
    )

    if not df.empty:
        df["ts"] = pd.to_datetime(df["ts"])
        df["minute"] = df["ts"].dt.floor("min")

    left, right = st.columns([2, 1])

    with left:
        st.markdown(f"#### {t('token_trends')}")
        if df.empty:
            st.info(t("run_some_agents"))
        else:
            agg = df.groupby("minute").agg(
                runs=("agent_id", "count"),
                latency=("latency_s", "mean"),
                total_tokens=("total_tokens", "sum"),
            ).reset_index()

            # Runs chart
            runs_chart = alt.Chart(agg).mark_line(point=True).encode(
                x="minute:T",
                y=alt.Y("runs:Q", title="runs"),
                tooltip=["minute:T", "runs:Q", "latency:Q", "total_tokens:Q"],
            ).properties(height=250)
            st.altair_chart(runs_chart, use_container_width=True)

            # Tokens chart (if any)
            if agg["total_tokens"].fillna(0).sum() > 0:
                token_chart = alt.Chart(agg).mark_area(opacity=0.35).encode(
                    x="minute:T",
                    y=alt.Y("total_tokens:Q", title=t("tokens_total")),
                    tooltip=["minute:T", "total_tokens:Q"]
                ).properties(height=220)
                st.altair_chart(token_chart, use_container_width=True)
            else:
                st.caption("Token usage not available for some providers/models in this session.")

            st.markdown(f"#### {t('latency_trend')}")
            latency_chart = alt.Chart(agg).mark_line(point=True, color="#6b7280").encode(
                x="minute:T",
                y=alt.Y("latency:Q", title=t("avg_latency")),
                tooltip=["minute:T", "latency:Q"]
            ).properties(height=220)
            st.altair_chart(latency_chart, use_container_width=True)

    with right:
        st.markdown(f"#### {t('model_distribution')}")
        if df.empty:
            st.info(t("no_data"))
        else:
            dist = df.groupby(["model"]).size().reset_index(name="runs").sort_values("runs", ascending=False)
            bar = alt.Chart(dist).mark_bar().encode(
                x=alt.X("runs:Q", title="runs"),
                y=alt.Y("model:N", sort="-x"),
                tooltip=["model:N", "runs:Q"]
            ).properties(height=260)
            st.altair_chart(bar, use_container_width=True)

        st.markdown(f"#### {t('provider_distribution')}")
        if df.empty:
            st.info(t("no_data"))
        else:
            pdist = df.groupby(["provider"]).size().reset_index(name="runs").sort_values("runs", ascending=False)
            bar2 = alt.Chart(pdist).mark_bar().encode(
                x=alt.X("runs:Q", title="runs"),
                y=alt.Y("provider:N", sort="-x"),
                tooltip=["provider:N", "runs:Q"]
            ).properties(height=260)
            st.altair_chart(bar2, use_container_width=True)

    st.markdown(f"#### {t('timeline')}")
    if df.empty:
        st.caption(t("no_data"))
    else:
        show_cols = [c for c in ["ts", "agent_id", "provider", "model", "latency_s", "prompt_tokens", "completion_tokens", "total_tokens"] if c in df.columns]
        st.dataframe(df[show_cols].sort_values("ts", ascending=False), use_container_width=True, hide_index=True)


# =========================================================
# Agent Studio (step-by-step + editable handoff)
# =========================================================
elif page == t("agent_studio"):
    st.subheader(t("agent_studio"))

    if not agents_ok:
        st.error("agents.yaml is not valid. Go to Files to repair/standardize.")
        if agents_errs:
            st.code("\n".join(agents_errs))
        st.stop()

    st.markdown(f"#### {t('run_pipeline')}")

    # Add step controls
    cols = st.columns([3, 2, 2, 2, 1.6])
    with cols[0]:
        picked = st.selectbox(t("agent"), [a["id"] for a in agents])
    with cols[1]:
        default_model = agent_id_to_agent.get(picked, {}).get("model", "gpt-4o-mini")
        picked_model = st.selectbox(t("model"), MODEL_CHOICES, index=(MODEL_CHOICES.index(default_model) if default_model in MODEL_CHOICES else 0))
    with cols[2]:
        picked_max = st.number_input(t("max_tokens"), min_value=256, max_value=30000, value=int(defaults.get("max_tokens", 12000)), step=256)
    with cols[3]:
        picked_temp = st.slider("temperature", 0.0, 1.0, float(defaults.get("temperature", 0.4)), 0.05)
    with cols[4]:
        if st.button(t("add_step"), use_container_width=True):
            st.session_state.pipeline.append({
                "agent_id": picked,
                "prompt": "",
                "model": picked_model,
                "max_tokens": int(picked_max),
                "temperature": float(picked_temp),
                "raw_output": "",
                "edited_output": "",
                "view_mode": "markdown",
                "latency_s": None
            })
            st.rerun()

    if st.button(t("reset_run")):
        st.session_state.pipeline = []
        st.rerun()

    st.markdown("---")

    if not st.session_state.pipeline:
        st.info("Add steps to build a run pipeline.")
    else:
        for idx, step in enumerate(st.session_state.pipeline):
            agent = agent_id_to_agent.get(step["agent_id"])
            if not agent:
                continue

            with st.expander(f"{t('step')} {idx+1}: {step['agent_id']}  •  {step.get('model')}", expanded=True):
                st.caption(t("step_prompt_help"))
                step["prompt"] = st.text_area(
                    t("prompt"),
                    value=step["prompt"],
                    height=120,
                    key=f"prompt_{idx}"
                )

                cA, cB, cC = st.columns([2, 2, 2])
                with cA:
                    step["model"] = st.selectbox(t("model"), MODEL_CHOICES, index=(MODEL_CHOICES.index(step["model"]) if step["model"] in MODEL_CHOICES else 0), key=f"model_{idx}")
                with cB:
                    step["max_tokens"] = st.number_input(t("max_tokens"), min_value=256, max_value=30000, value=int(step["max_tokens"]), step=256, key=f"mt_{idx}")
                with cC:
                    step["temperature"] = st.slider("temperature", 0.0, 1.0, float(step["temperature"]), 0.05, key=f"temp_{idx}")

                # Determine step input
                if idx == 0:
                    step_input = step["prompt"]
                else:
                    prev = st.session_state.pipeline[idx - 1]
                    prev_text = (prev.get("edited_output") or prev.get("raw_output") or "")
                    if step["prompt"].strip():
                        step_input = prev_text + "\n\n[USER INSTRUCTION FOR THIS STEP]\n" + step["prompt"]
                    else:
                        step_input = prev_text

                run_cols = st.columns([1.2, 2.8])
                with run_cols[0]:
                    run_clicked = st.button(t("run"), key=f"run_{idx}", use_container_width=True)
                with run_cols[1]:
                    st.caption(t("collapsed_hint"))

                if run_clicked:
                    with st.status(f"{t('status')}: {step['agent_id']} …", expanded=True) as status:
                        status.write(f"provider=auto | model={step['model']} | max_tokens={step['max_tokens']} | temperature={step['temperature']}")
                        try:
                            result = run_agent(
                                agent=agent,
                                user_input=step_input,
                                keys=keys,
                                overrides={
                                    "provider": "auto",
                                    "model": step["model"],
                                    "max_tokens": step["max_tokens"],
                                    "temperature": step["temperature"],
                                }
                            )
                            step["raw_output"] = result["text"]
                            step["latency_s"] = result["latency_s"]
                            usage = result.get("usage") or {}

                            st.session_state.run_log.append({
                                "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
                                "agent_id": step["agent_id"],
                                "provider": result.get("provider"),
                                "model": result.get("model"),
                                "latency_s": float(result.get("latency_s", 0.0)),
                                "prompt_tokens": usage.get("prompt_tokens"),
                                "completion_tokens": usage.get("completion_tokens"),
                                "total_tokens": usage.get("total_tokens"),
                            })
                            status.update(label=f"{t('completed_in')} {result['latency_s']:.2f}s", state="complete")
                        except Exception as e:
                            status.update(label=f"{t('failed')}: {step['agent_id']}", state="error")
                            st.exception(e)
                    st.rerun()

                vm = st.radio(t("view_mode"), [t("markdown"), t("text")], horizontal=True, key=f"vm_{idx}")
                step["view_mode"] = "markdown" if vm == t("markdown") else "text"

                st.markdown(f"**{t('output')}**")
                if step["view_mode"] == "markdown":
                    st.markdown(step["raw_output"] or "_(empty)_")
                else:
                    st.code(step["raw_output"] or "", language="text")

                st.markdown(f"**{t('edit_output')}**")
                step["edited_output"] = st.text_area(
                    "edited_output",
                    value=(step["edited_output"] or step["raw_output"]),
                    height=200,
                    label_visibility="collapsed",
                    key=f"edit_{idx}"
                )

        st.markdown("---")
        st.markdown(f"#### {t('live_log')}")
        if st.session_state.run_log:
            st.dataframe(pd.DataFrame(st.session_state.run_log).tail(50), use_container_width=True, hide_index=True)
        else:
            st.caption(t("no_data"))


# =========================================================
# Document Intelligence (paste/upload + run + editable output + downloads)
# =========================================================
elif page == t("doc_intel"):
    st.subheader(t("doc_intel"))

    if not agents_ok:
        st.error("agents.yaml is not valid. Go to Files to repair/standardize.")
        if agents_errs:
            st.code("\n".join(agents_errs))
        st.stop()

    left, right = st.columns(2)

    with left:
        mode = st.radio(t("mode"), [t("paste_text"), t("upload_file")], horizontal=True)

        if mode == t("paste_text"):
            txt = st.text_area(t("input"), height=260, placeholder="Paste text/Markdown here...")
            kind = "text"
        else:
            up = st.file_uploader("Upload (.txt .md .pdf .png .jpg)", type=["txt", "md", "pdf", "png", "jpg", "jpeg"])
            txt, kind = extract_from_upload(up)
            st.caption(f"{t('uploaded_detected')}: {kind or '—'}")
            st.text_area(t("extracted_input"), value=txt, height=220)

        st.markdown(f"#### {t('processing_agent_model')}")
        agent_ids = [a["id"] for a in agents]
        default_doc_agent = "doc-intel-extractor" if "doc-intel-extractor" in agent_ids else agent_ids[0]
        aid = st.selectbox(t("agent"), agent_ids, index=agent_ids.index(default_doc_agent))
        model = st.selectbox(t("model"), MODEL_CHOICES, index=MODEL_CHOICES.index("gemini-2.5-flash-lite") if "gemini-2.5-flash-lite" in MODEL_CHOICES else 0)
        max_tokens = st.number_input(t("max_tokens"), min_value=256, max_value=30000, value=12000, step=256)
        run_doc = st.button(t("run"), use_container_width=True)

    with right:
        st.markdown(f"#### {t('result')}")
        if "doc_out" not in st.session_state:
            st.session_state.doc_out = ""

        if run_doc:
            agent = agent_id_to_agent[aid]
            with st.status(f"{t('status')}: {aid} …", expanded=True) as status:
                try:
                    result = run_agent(agent, txt, keys, {"provider": "auto", "model": model, "max_tokens": max_tokens, "temperature": agent.get("temperature", 0.3)})
                    st.session_state.doc_out = result["text"]
                    usage = result.get("usage") or {}
                    st.session_state.run_log.append({
                        "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
                        "agent_id": aid,
                        "provider": result.get("provider"),
                        "model": result.get("model"),
                        "latency_s": float(result.get("latency_s", 0.0)),
                        "prompt_tokens": usage.get("prompt_tokens"),
                        "completion_tokens": usage.get("completion_tokens"),
                        "total_tokens": usage.get("total_tokens"),
                    })
                    status.update(label=f"{t('completed_in')} {result['latency_s']:.2f}s", state="complete")
                except Exception as e:
                    status.update(label=t("failed"), state="error")
                    st.exception(e)

        st.session_state.doc_out = st.text_area(t("output"), value=st.session_state.doc_out, height=420)
        st.download_button(t("download_md"), data=st.session_state.doc_out.encode("utf-8"), file_name="document_intel.md", mime="text/markdown")
        st.download_button(t("download_txt"), data=st.session_state.doc_out.encode("utf-8"), file_name="document_intel.txt", mime="text/plain")


# =========================================================
# Files: agents.yaml + SKILL.md upload/edit/download + standardize + optional AI Repair
# =========================================================
else:
    st.subheader(t("files"))
    st.caption(t("file_note"))

    c1, c2 = st.columns(2)

    with c1:
        st.markdown("### agents.yaml")
        uploaded = st.file_uploader(t("upload") + " agents.yaml", type=["yaml", "yml"], key="up_agents")

        if uploaded is not None:
            raw_text = uploaded.getvalue().decode("utf-8", errors="ignore")
            raw_obj = parse_yaml(raw_text)
            std_obj = standardize_agents_yaml(raw_obj)
            st.session_state.agents_yaml_text = dump_yaml(std_obj)
            st.success(t("standardized"))

        btns = st.columns([1.3, 1.3, 1.6])
        with btns[0]:
            if st.button(t("standardize_now"), use_container_width=True):
                obj = parse_yaml(st.session_state.agents_yaml_text)
                st.session_state.agents_yaml_text = dump_yaml(standardize_agents_yaml(obj))
                st.success(t("standardized"))
        with btns[1]:
            if st.button(t("validate"), use_container_width=True):
                obj = standardize_agents_yaml(parse_yaml(st.session_state.agents_yaml_text))
                ok, errs = validate_standard_agents_yaml(obj)
                if ok:
                    st.success(t("valid_standard"))
                else:
                    st.error(t("invalid_standard"))
                    st.code("\n".join(errs))
        with btns[2]:
            # Optional AI Repair: uses an agent id if present (yaml-linter-repair preferred)
            repair_agent_id = "yaml-linter-repair" if "yaml-linter-repair" in agent_id_to_agent else None
            if st.button(t("repair_ai"), use_container_width=True, disabled=(repair_agent_id is None)):
                if repair_agent_id is None:
                    st.warning("No yaml-linter-repair agent in agents.yaml")
                else:
                    agent = agent_id_to_agent[repair_agent_id]
                    with st.status(f"{t('status')}: {repair_agent_id} …", expanded=True) as status:
                        try:
                            result = run_agent(
                                agent=agent,
                                user_input=st.session_state.agents_yaml_text,
                                keys=keys,
                                overrides={"provider": "auto", "model": agent.get("model", "gpt-4o-mini"), "max_tokens": int(agent.get("max_tokens", 8000)), "temperature": float(agent.get("temperature", 0.1))}
                            )
                            # Ensure result is standardized after AI repair too
                            repaired_obj = standardize_agents_yaml(parse_yaml(result["text"]))
                            st.session_state.agents_yaml_text = dump_yaml(repaired_obj)
                            status.update(label=f"{t('completed_in')} {result['latency_s']:.2f}s", state="complete")
                        except Exception as e:
                            status.update(label=t("failed"), state="error")
                            st.exception(e)

        st.session_state.agents_yaml_text = st.text_area(t("yaml_editor"), value=st.session_state.agents_yaml_text, height=520)

        # Validate current content (standardized view)
        obj = standardize_agents_yaml(parse_yaml(st.session_state.agents_yaml_text))
        ok, errs = validate_standard_agents_yaml(obj)
        if ok:
            st.success(t("valid_standard"))
        else:
            st.error(t("invalid_standard"))
            st.markdown(f"**{t('errors')}**")
            st.code("\n".join(errs))

        st.download_button(t("download"), data=dump_yaml(obj).encode("utf-8"), file_name="agents.yaml", mime="text/yaml")

    with c2:
        st.markdown("### SKILL.md")
        uploaded_md = st.file_uploader(t("upload") + " SKILL.md", type=["md"], key="up_skill")
        if uploaded_md is not None:
            st.session_state.skill_md_text = uploaded_md.getvalue().decode("utf-8", errors="ignore")

        st.session_state.skill_md_text = st.text_area(t("skill_editor"), value=st.session_state.skill_md_text, height=520)
        st.download_button(t("download"), data=st.session_state.skill_md_text.encode("utf-8"), file_name="SKILL.md", mime="text/markdown")
