import asyncio
import traceback

import chainlit as cl

from graphs.planner_graph import (
    planner_graph
)


NODE_PROGRESS = {
    "planner": "Planning research tasks...",
    "reflection": "Checking research coverage and gaps...",
    "replanner": "Creating follow-up tasks for missing gaps...",
    "synthesizer": "Writing the final report...",
    "judge": "Evaluating report quality...",
}


STREAM_DONE = object()


def next_stream_update(
    stream
):

    return next(
        stream,
        STREAM_DONE
    )


def task_progress(
    state: dict
) -> str:

    todos = state.get(
        "todos",
        []
    )

    if not todos:
        return ""

    completed = sum(
        1
        for todo in todos
        if todo.status in {
            "completed",
            "failed"
        }
    )

    total = len(
        todos
    )

    current_task = state.get(
        "current_task"
    )

    if current_task:
        return (
            f"Completed task {completed}/{total}: "
            f"{current_task}"
        )

    return (
        f"Research tasks ready: {total}"
    )


def progress_message(
    node_name: str,
    state: dict
) -> str:

    if node_name in {
        "planner",
        "executor",
        "replanner",
    }:
        return task_progress(
            state
        )

    if node_name == "reflection":
        decision = state.get(
            "reflection_decision",
            ""
        )

        if decision:
            return (
                "Checked research coverage. "
                f"Decision: {decision}"
            )

    return NODE_PROGRESS.get(
        node_name,
        ""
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

        result = initial_state.copy()

        stream = planner_graph.stream(
            initial_state,
            stream_mode="updates"
        )

        while True:

            update = await asyncio.to_thread(
                next_stream_update,
                stream
            )

            if update is STREAM_DONE:
                break

            for node_name, node_update in update.items():

                if isinstance(
                    node_update,
                    dict
                ):

                    result.update(
                        node_update
                    )

                message_text = progress_message(
                    node_name,
                    result
                )

                if message_text:

                    status.content = message_text

                    await status.update()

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

        if (
            str(e)
            ==
            "ALL_LLM_PROVIDERS_EXHAUSTED"
        ):

            status.content = (
                "Research paused because all free LLM providers "
                "are currently out of quota.\n\n"
                "Gemini quota was exhausted, and Groq also returned "
                "a rate-limit/quota error. Please wait for the free "
                "quota window to reset, then try again."
            )

            await status.update()

            return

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
