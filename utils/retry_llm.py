import time

from config.llm import (
    create_gemini_llm,
    llm
)

from utils.retry_groq import (
    safe_groq_invoke
)

from utils.session_llm_keys import (
    get_session_gemini_api_key
)


gemini_available = True


def is_quota_error(
    error: Exception
) -> bool:

    error_text = str(error).lower()

    return (
        "quota" in error_text
        or
        "resource_exhausted" in error_text
        or
        "resource exhausted" in error_text
        or
        "too many requests" in error_text
        or
        "429" in error_text
    )


def should_retry(error: Exception) -> bool:
    """
    Determine whether an LLM error
    should be retried.
    """

    error_text = str(error).lower()

    non_retryable_errors = [
        "invalid api key",
        "permission denied",
        "authentication",
        "unauthorized",
        "api key",
        "billing"
    ]

    for keyword in non_retryable_errors:

        if keyword in error_text:
            return False

    return True


def safe_llm_invoke(
    prompt: str,
    max_retries: int = 3,
    delay: int = 5
):

    global gemini_available

    session_api_key = get_session_gemini_api_key()
    active_llm = (
        create_gemini_llm(
            session_api_key
        )
        if session_api_key
        else llm
    )
    can_use_gemini = (
        bool(session_api_key)
        or gemini_available
    )

    if not can_use_gemini:

        print(
            "\nGemini quota is marked unavailable."
        )

        print(
            "Using Groq directly..."
        )

        return safe_groq_invoke(
            prompt
        )

    last_error = None

    for attempt in range(max_retries):

        try:

            return active_llm.invoke(prompt)

        except Exception as e:

            last_error = e

            if is_quota_error(
                e
            ):

                if not session_api_key:
                    gemini_available = False

                print(
                    "\nGemini quota exhausted."
                )

                print(
                    "Switching to Groq..."
                )

                return safe_groq_invoke(
                    prompt
                )

            if not should_retry(e):

                print(
                    "\nNon-retryable LLM error detected."
                )

                raise e

            print(
                f"\nLLM call failed "
                f"(attempt {attempt + 1}/{max_retries})"
            )

            print(str(e))

            if attempt < max_retries - 1:

                print(
                    f"Retrying in {delay} seconds..."
                )

                time.sleep(delay)

    raise last_error
