from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()


def create_groq_llm(
    api_key: str | None = None
):
    kwargs = {
        "model": "llama-3.3-70b-versatile",
        "temperature": 0
    }

    if api_key:
        kwargs["api_key"] = api_key

    return ChatGroq(
        **kwargs
    )


groq_llm = create_groq_llm()
