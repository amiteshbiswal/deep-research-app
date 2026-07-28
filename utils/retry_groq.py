import time

from config.groq_llm import (
    create_groq_llm,
    groq_llm
)

from utils.session_llm_keys import (
    get_session_groq_api_key
)


def should_retry(error: Exception) -> bool:

    error_text = str(error).lower()

    non_retryable_errors = [
        "invalid api key",
        "authentication",
        "unauthorized",
        "permission denied",

        "rate_limit_exceeded",
        "quota",
        "tokens per day",
        "resource exhausted",
        "billing"
    ]

    for keyword in non_retryable_errors:

        if keyword in error_text:
            return False

    return True


def safe_groq_invoke(
    prompt: str,
    max_retries: int = 3,
    delay: int = 3
):

    last_error = None
    session_api_key = get_session_groq_api_key()
    active_groq_llm = (
        create_groq_llm(
            session_api_key
        )
        if session_api_key
        else groq_llm
    )

    for attempt in range(max_retries):

        try:

            return active_groq_llm.invoke(prompt)

        except Exception as e:

            last_error = e

            if not should_retry(e):

                print(
                    "\nGroq quota/rate limit reached."
                )

                print(
                    "Stopping execution."
                )

                raise RuntimeError(
                    "ALL_LLM_PROVIDERS_EXHAUSTED"
                )

            print(
                f"\nGroq call failed "
                f"(attempt {attempt + 1}/{max_retries})"
            )

            print(str(e))

            if attempt < max_retries - 1:

                time.sleep(delay)

    raise last_error
