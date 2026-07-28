from contextlib import contextmanager
from contextvars import ContextVar
from typing import Optional, TypedDict


class SessionLLMKeys(TypedDict, total=False):
    gemini_api_key: str
    groq_api_key: str


_session_llm_keys: ContextVar[SessionLLMKeys] = ContextVar(
    "session_llm_keys",
    default={}
)


def get_session_llm_keys() -> SessionLLMKeys:
    return _session_llm_keys.get()


def get_session_gemini_api_key() -> Optional[str]:
    return get_session_llm_keys().get(
        "gemini_api_key"
    )


def get_session_groq_api_key() -> Optional[str]:
    return get_session_llm_keys().get(
        "groq_api_key"
    )


@contextmanager
def use_session_llm_keys(keys: SessionLLMKeys):
    clean_keys = {
        key: value.strip()
        for key, value in keys.items()
        if value and value.strip()
    }

    token = _session_llm_keys.set(
        clean_keys
    )

    try:
        yield

    finally:
        _session_llm_keys.reset(
            token
        )
