"""配置读取。

单独抽出来是为了处理一类很常见的坑：`.env` 文件被保存成「带 BOM 的 UTF-8」，
导致环境变量的名字前面多出一个不可见字符（\\ufeff），看起来配了、实际读不到。
这里对变量名和值都做一次清洗，避免因为编辑器的问题让服务静默走降级。
"""
import os

from dotenv import load_dotenv

load_dotenv()

DEFAULT_BASE = "https://api.deepseek.com"
DEFAULT_MODEL = "deepseek-chat"


def _clean(text: str) -> str:
    return text.strip().strip('"').strip("'").lstrip("\ufeff").strip()


def _get(name: str, default: str = "") -> str:
    """按名字取环境变量，容忍变量名被 BOM 污染、值带引号或空白。"""
    target = name.upper()
    for key, value in os.environ.items():
        if key.strip().lstrip("\ufeff").upper() == target:
            cleaned = _clean(value)
            if cleaned:
                return cleaned
    return default


def get_api_key() -> str:
    return _get("DS_KEY")


def has_api_key() -> bool:
    return len(get_api_key()) > 0


def get_model() -> str:
    return _get("LLM_MODEL", DEFAULT_MODEL)


def get_base_url() -> str:
    return _get("LLM_BASE_URL", DEFAULT_BASE).rstrip("/")
