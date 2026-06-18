from graphs.web_search_graph import (
    web_search_graph
)


def web_search_agent(
    project_goal: str,
    task: str
):

    result = web_search_graph.invoke(
        {
            "project_goal":
            project_goal,

            "task":
            task,

            "query": "",

            "web_results": "",

            "research_notes": ""
        }
    )

    return result[
        "research_notes"
    ]