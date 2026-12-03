import os
from functools import lru_cache
from dotenv import load_dotenv

load_dotenv()


@lru_cache(maxsize=4)
def _build_llm(model: str, temperature: float, max_tokens: int):
    from langchain_groq import ChatGroq
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError(
            "Falta GROQ_API_KEY. Configúrala en el archivo .env o en las variables de Railway."
        )
    return ChatGroq(
        api_key=api_key,
        model=model,
        temperature=temperature,
        max_tokens=max_tokens,
        timeout=60,
        max_retries=2,
    )


def crear_llm(temperature: float | None = None, max_tokens: int | None = None,
              modelo: str | None = None):
    """Fábrica única de modelos. Este proyecto utiliza exclusivamente Groq."""
    model = modelo or os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
    temp = float(os.getenv("TEMPERATURE", "0.3")) if temperature is None else temperature
    tokens = int(os.getenv("MAX_TOKENS", "1800")) if max_tokens is None else max_tokens
    return _build_llm(model, temp, tokens)
