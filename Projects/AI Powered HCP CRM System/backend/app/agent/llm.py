import os
from langchain_groq import ChatGroq

_llm_cache = {}


def get_llm(model: str | None = None) -> ChatGroq:
    """Returns a cached ChatGroq client. Defaults to gemma2-9b-it (per spec);
    falls back to llama-3.3-70b-versatile if you swap models via .env."""
    model_name = model or os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
    if model_name not in _llm_cache:
        _llm_cache[model_name] = ChatGroq(
            model=model_name,
            api_key=os.getenv("GROQ_API_KEY"),
            temperature=0.2,
        )
    return _llm_cache[model_name]
