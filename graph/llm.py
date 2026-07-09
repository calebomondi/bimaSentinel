from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from langchain_qwq import ChatQwen
from graph.config import cfg
from graph.logging import logger

GOOGLE_MODELS = ["gemini-3.5-flash", "gemini-2.5-flash", "gemini-2.5-flash-lite"]
GROQ_MODELS = ["llama-3.3-70b-versatile", "openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.6-27b", "qwen/qwen3-32b"]
QWEN_MODELS = ["qwen3.7-plus","qwen3.7-max"]

def llm(provider: str = "gemini", model: str | None = None):
    if provider == "groq":
        m = model or GROQ_MODELS[0]
        logger.info("Using Groq LLM (%s)", m)
        return ChatGroq(
            model=m,
            groq_api_key=cfg.groq_api_key,
            temperature=0
        )
    
    m = model or GOOGLE_MODELS[0]
    logger.info("Using Gemini LLM (%s)", m)
    return ChatGoogleGenerativeAI(
        model=m,
        google_api_key=cfg.google_api_key,
        temperature=0
    )