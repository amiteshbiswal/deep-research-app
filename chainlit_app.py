import traceback

import chainlit as cl

from graphs.planner_graph import (
    planner_graph
)


@cl.on_chat_start
async def start():

    await cl.Message(
        content=(
            "🚀 Autonomous Cognitive Engine\n\n"
            "Enter a research topic and I will:\n"
            "- Plan research tasks\n"
            "- Perform web research\n"
            "- Analyze findings\n"
            "- Reflect on coverage\n"
            "- Generate a final report\n"
            "- Evaluate report quality"
        )
    ).send()


@cl.on_message
async def main(message: cl.Message):

    user_request = message.content

    status = cl.Message(
        content="🚀 Starting research..."
    )

    await status.send()

    initial_state = {

        "user_request": user_request,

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

    try:

        status.content = (
            "📋 Planning and executing research..."
        )

        await status.update()

        print("\n=== BEFORE GRAPH INVOCATION ===")

        result = planner_graph.invoke(
            initial_state
        )

        print("\n=== AFTER GRAPH INVOCATION ===")

        status.content = (
            "⚖️ Evaluating report quality..."
        )

        await status.update()

        final_report = result.get(
            "final_report",
            "No report generated."
        )

        evaluation = result.get(
            "evaluation",
            "No evaluation available."
        )

        await cl.Message(
            content=(
                "# 📄 Final Report\n\n"
                f"{final_report}"
            )
        ).send()

        await cl.Message(
            content=(
                "# ⚖️ Report Evaluation\n\n"
                f"{evaluation}"
            )
        ).send()

        await status.remove()

    except RuntimeError as e:

        print(
            f"\n=== RUNTIME ERROR CAUGHT === {e}"
        )

        try:
            await status.remove()
        except Exception:
            pass

        if (
            str(e)
            ==
            "ALL_LLM_PROVIDERS_EXHAUSTED"
        ):

            await cl.Message(
                content=(
                    "❌ Research stopped.\n\n"
                    "Gemini quota exhausted and "
                    "Groq quota/rate limit was also reached.\n\n"
                    "Please try again later."
                )
            ).send()

        else:

            await cl.Message(
                content=(
                    "❌ Runtime Error\n\n"
                    f"{str(e)}"
                )
            ).send()

    except Exception as e:

        print(
            f"\n=== GENERAL ERROR CAUGHT === "
            f"{type(e).__name__}: {e}"
        )

        traceback.print_exc()

        try:
            await status.remove()
        except Exception:
            pass

        await cl.Message(
            content=(
                "❌ Unexpected Error\n\n"
                f"{str(e)}"
            )
        ).send()