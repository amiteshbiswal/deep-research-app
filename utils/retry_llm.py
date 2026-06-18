import time

from config.llm import llm

from utils.retry_groq import (
    safe_groq_invoke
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

    last_error = None

    for attempt in range(max_retries):

        try:

            return llm.invoke(prompt)

        except Exception as e:

            last_error = e

            error_text = str(e).lower()

            # Gemini quota exhausted
            if (
                "quota" in error_text
                or
                "resource_exhausted" in error_text
            ):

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