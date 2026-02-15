"""
OpenRouter LLM client for LangChain (OpenAI-compatible API).
"""
from langchain_openai import ChatOpenAI

from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, OPENROUTER_MODEL


def get_llm(temperature: float = 0.3) -> ChatOpenAI:
    # OpenRouter expects Authorization: Bearer; optional headers can help with some providers
    return ChatOpenAI(
        base_url=OPENROUTER_BASE_URL,
        api_key=OPENROUTER_API_KEY,
        model=OPENROUTER_MODEL,
        temperature=temperature,
        default_headers={
            "HTTP-Referer": "http://localhost:3000",
            "X-Title": "Study Plan Generator",
        },
    )
