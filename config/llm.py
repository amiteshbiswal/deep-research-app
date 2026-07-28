from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()


def create_gemini_llm(
    api_key: str | None = None
):
    kwargs = {
        "model": "gemini-2.5-flash",
        "temperature": 0,
        "max_retries": 0
    }

    if api_key:
        kwargs["api_key"] = api_key

    return ChatGoogleGenerativeAI(
        **kwargs
    )


llm = create_gemini_llm()
