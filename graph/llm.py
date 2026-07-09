from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from langchain_qwq import ChatQwen
from graph.config import cfg
from graph.logging import logger

GOOGLE_MODELS = ["gemini-3.5-flash", "gemini-2.5-flash"]
GROQ_MODELS = ["llama-3.3-70b-versatile"]
QWEN_MODELS: list[str] = []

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