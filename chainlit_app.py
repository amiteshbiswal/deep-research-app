import asyncio
import traceback
import re

import chainlit as cl

from graphs.planner_graph import (
    planner_graph
)
from graphs.router_llm import choose_agent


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

        workflow_step = cl.Step(name="🤖 ACE Research Pipeline")
        await workflow_step.send()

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

                # Dynamically create visual steps for each active node
                if node_name == "planner":
                    planner_step = cl.Step(
                        name="📋 Planning Research Tasks",
                        parent_id=workflow_step.id
                    )
                    await planner_step.send()
                    
                    tasks_list = "\n".join([f"- [ ] {todo.task}" for todo in result.get("todos", [])])
                    planner_step.output = f"Generated research plan:\n\n{tasks_list}"
                    await planner_step.update()

                elif node_name == "executor":
                    task_name = node_update.get("current_task")
                    if task_name:
                        completed = sum(
                            1
                            for todo in result.get("todos", [])
                            if todo.status in {"completed", "failed"}
                        )
                        total = len(result.get("todos", []))
                        
                        selected_agent = choose_agent(result.get("user_request"), task_name)
                        agent_icon = "🔍" if selected_agent == "WEB_SEARCH_AGENT" else "📊"
                        
                        task_step = cl.Step(
                            name=f"{agent_icon} Task {completed}/{total}: {task_name}",
                            parent_id=workflow_step.id
                        )
                        await task_step.send()
                        
                        filename = task_name.lower()
                        filename = re.sub(r"[^a-z0-9\s]", "", filename)
                        filename = "_".join(filename.split()[:5]) + ".md"
                        file_content = result.get("files", {}).get(filename, "No notes generated.")
                        
                        task_step.output = (
                            f"**Assigned Agent**: `{selected_agent}`\n"
                            f"**Output File**: `{filename}`\n\n"
                            f"### 📝 Research Notes\n"
                            f"{file_content}"
                        )
                        await task_step.update()

                elif node_name == "reflection":
                    decision = result.get("reflection_decision")
                    reason = result.get("reflection_reason")
                    
                    decision_icon = "✅" if decision == "YES" else "❌"
                    
                    reflection_step = cl.Step(
                        name=f"⚖️ Reflection Decision: {decision_icon} {decision}",
                        parent_id=workflow_step.id
                    )
                    await reflection_step.send()
                    
                    reflection_step.output = f"### 🧐 Analysis Coverage Evaluation\n\n{reason}"
                    await reflection_step.update()

                elif node_name == "replanner":
                    new_todos = [todo.task for todo in result.get("todos", [])[7:]]
                    
                    replanner_step = cl.Step(
                        name="🔄 Re-planning Follow-up Tasks",
                        parent_id=workflow_step.id
                    )
                    await replanner_step.send()
                    
                    tasks_list = "\n".join([f"- [ ] {task}" for task in new_todos])
                    replanner_step.output = f"Reflection determined information was insufficient. Generated 5 new follow-up tasks:\n\n{tasks_list}"
                    await replanner_step.update()

                elif node_name == "synthesizer":
                    synthesizer_step = cl.Step(
                        name="✍️ Synthesizing Final Report",
                        parent_id=workflow_step.id
                    )
                    await synthesizer_step.send()
                    synthesizer_step.output = "Compiling all research notes and writing the final report..."
                    await synthesizer_step.update()

                elif node_name == "judge":
                    judge_step = cl.Step(
                        name="🎓 Evaluating Report Quality",
                        parent_id=workflow_step.id
                    )
                    await judge_step.send()
                    judge_step.output = "Running final evaluator on report completeness, accuracy, and clarity..."
                    await judge_step.update()

                message_text = progress_message(
                    node_name,
                    result
                )

                if message_text:

                    status.content = message_text

                    await status.update()

        workflow_step.output = "ACE Autonomous Research Workflow completed successfully!"
        await workflow_step.update()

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
