from graphs.planner_graph import (
    planner_graph
)


initial_state = {
    "user_request":
    """
    Generate a comprehensive report on global AI regulations in healthcare
    across the United States, European Union, India, China, and Japan.

    Include:
    - Legal frameworks
    - Regulatory bodies
    - Ethical concerns
    - Data privacy requirements
    - Market adoption
    - Real-world case studies
    - Future trends
    - Policy recommendations
    """,

    "todos": [],

    "current_task": None,

    "files": {},

    "execution_count": 0,

    "max_iterations": 15,

    "final_report": "",

    "evaluation": "",

    "reflection_decision": "",

    "reflection_reason": "",

    "reflection_cycles": 0,

    "replanned": False,
}


print(
    "\nStarting Autonomous Cognitive Engine...\n"
)


try:

    result = planner_graph.invoke(
        initial_state
    )

except RuntimeError as e:

    if (
        str(e)
        ==
        "ALL_LLM_PROVIDERS_EXHAUSTED"
    ):

        print(
            "\nSorry, all available "
            "LLM providers have exhausted "
            "their free quota."
        )

        print(
            "\nPlease try again later."
        )

        exit()

    raise


print("\nCurrent Task:")

print(
    result["current_task"]
)

print("\nTodos:\n")

for todo in result["todos"]:

    print(todo)

print("\nFiles:\n")

for filename, content in result["files"].items():

    print(f"\n{filename}")

    print("-" * 50)

    print(content[:300])

    print("\n")


if result.get(
    "reflection_decision"
):

    print(
        "\nREFLECTION DECISION:"
    )

    print(
        result["reflection_decision"]
    )

    print(
        "\nREFLECTION REASON:"
    )

    print(
        result["reflection_reason"]
    )


print("\nFINAL REPORT:\n")

print("=" * 80)

print(
    result["final_report"]
)

print("=" * 80)

print("\nREPORT EVALUATION:\n")

print("=" * 80)

print(
    result["evaluation"]
)

print("=" * 80)