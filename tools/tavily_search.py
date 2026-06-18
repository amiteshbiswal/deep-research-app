from tavily import TavilyClient
from config.settings import TAVILY_API_KEY


client = TavilyClient(
    api_key=TAVILY_API_KEY
)


def search_web(
    query: str,
    max_results: int = 5
) -> str:
    """
    Search the web using Tavily and return
    formatted text results.
    """

    response = client.search(
        query=query,
        max_results=max_results
    )

    results = response.get(
        "results",
        []
    )

    if not results:
        return "No search results found."

    formatted_results = []

    for result in results:

        title = result.get(
            "title",
            ""
        )

        content = result.get(
            "content",
            ""
        )

        url = result.get(
            "url",
            ""
        )

        formatted_results.append(
            f"""
Title: {title}

Content:
{content}

Source:
{url}
"""
        )

    return "\n\n".join(
        formatted_results
    )