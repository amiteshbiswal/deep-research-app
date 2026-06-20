from typing_extensions import TypedDict

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from tools.tavily_search import (
    search_web
)


class WebSearchState(TypedDict):

    project_goal: str

    task: str

    query: str

    web_results: str

    research_notes: str


def generate_query_node(
    state: WebSearchState
):
    """
    Generate a search query without
    using an LLM.

    Tavily works well with natural
    language task descriptions.
    """

    query = state["task"]

    print(
        f"Web Search Query: {query}"
    )

    return {
        "query": query
    }


def tavily_search_node(
    state: WebSearchState
):

    results = search_web(
        state["query"]
    )

    return {
        "web_results": results
    }


def summarize_results_node(
    state: WebSearchState
):

    notes = f"""
Project Goal:
{state['project_goal']}

Current Task:
{state['task']}

Research Notes:
The following source-backed notes were collected
from web search results. Use them as evidence for
analysis and final report generation.

{state['web_results']}
"""

    return {
        "research_notes":
        notes.strip()
    }


builder = StateGraph(
    WebSearchState
)

builder.add_node(
    "generate_query",
    generate_query_node
)

builder.add_node(
    "search_web",
    tavily_search_node
)

builder.add_node(
    "summarize",
    summarize_results_node
)

builder.add_edge(
    START,
    "generate_query"
)

builder.add_edge(
    "generate_query",
    "search_web"
)

builder.add_edge(
    "search_web",
    "summarize"
)

builder.add_edge(
    "summarize",
    END
)

web_search_graph = (
    builder.compile()
)
