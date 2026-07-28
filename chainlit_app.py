import asyncio
import copy
import traceback
import re

import chainlit as cl

from graphs.planner_graph import (
    planner_graph
)
from graphs.router_llm import choose_agent
from utils.session_llm_keys import (
    use_session_llm_keys
)


NODE_PROGRESS = {
    "planner": "Planning research tasks...",
    "reflection": "Checking research coverage and gaps...",
    "replanner": "Creating follow-up tasks for missing gaps...",
    "synthesizer": "Writing the final report...",
    "judge": "Evaluating report quality...",
}

LLM_KEYS_SESSION_KEY = "llm_api_keys"
RESUME_STATE_SESSION_KEY = "paused_research_state"
RESUME_REQUEST_SESSION_KEY = "paused_research_request"
GEMINI_SETTING_ID = "gemini_api_key"
GROQ_SETTING_ID = "groq_api_key"
RETRY_ACTION_NAME = "retry_with_session_key"
STREAM_DONE = object()


def next_stream_update(
    stream
):

    return next(
        stream,
        STREAM_DONE
    )


def clean_key(
    value: str | None
) -> str:

    return (
        value
        or ""
    ).strip()


def save_session_llm_keys(
    gemini_api_key: str | None = None,
    groq_api_key: str | None = None
):

    current_keys = cl.user_session.get(
        LLM_KEYS_SESSION_KEY,
        {}
    )

    updated_keys = {
        **current_keys
    }

    gemini_api_key = clean_key(
        gemini_api_key
    )

    groq_api_key = clean_key(
        groq_api_key
    )

    if gemini_api_key:
        updated_keys[GEMINI_SETTING_ID] = gemini_api_key

    if groq_api_key:
        updated_keys[GROQ_SETTING_ID] = groq_api_key

    cl.user_session.set(
        LLM_KEYS_SESSION_KEY,
        updated_keys
    )

    return updated_keys


def get_session_llm_keys() -> dict:

    keys = cl.user_session.get(
        LLM_KEYS_SESSION_KEY,
        {}
    )

    return keys or {}


def build_initial_state(
    user_request: str
) -> dict:

    return {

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


def prepare_resume_state(
    state: dict
) -> dict:

    resume_state = copy.deepcopy(
        state
    )

    for todo in resume_state.get(
        "todos",
        []
    ):

        if todo.status == "in_progress":
            todo.status = "pending"

    return resume_state


def store_resume_state(
    user_request: str,
    state: dict
):

    cl.user_session.set(
        RESUME_REQUEST_SESSION_KEY,
        user_request
    )

    cl.user_session.set(
        RESUME_STATE_SESSION_KEY,
        prepare_resume_state(
            state
        )
    )


def clear_resume_state():

    cl.user_session.set(
        RESUME_REQUEST_SESSION_KEY,
        None
    )

    cl.user_session.set(
        RESUME_STATE_SESSION_KEY,
        None
    )


def has_session_llm_key() -> bool:

    keys = get_session_llm_keys()

    return bool(
        keys.get(
            GEMINI_SETTING_ID
        )
        or
        keys.get(
            GROQ_SETTING_ID
        )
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


async def send_llm_key_settings():

    keys = get_session_llm_keys()

    settings = await cl.ChatSettings(
        [
            cl.input_widget.TextInput(
                id=GEMINI_SETTING_ID,
                label="Gemini API Key",
                initial=keys.get(
                    GEMINI_SETTING_ID,
                    ""
                ),
                placeholder="Optional: paste your Gemini key if quota is exhausted",
                description="Stored only in this chat session. Leave blank to use the app default."
            ),
            cl.input_widget.TextInput(
                id=GROQ_SETTING_ID,
                label="Groq API Key",
                initial=keys.get(
                    GROQ_SETTING_ID,
                    ""
                ),
                placeholder="Optional: paste your Groq key if quota is exhausted",
                description="Stored only in this chat session. Leave blank to use the app default."
            )
        ]
    ).send()


    settings = settings or {}
    save_session_llm_keys(
        settings.get(
            GEMINI_SETTING_ID
        ),
        settings.get(
            GROQ_SETTING_ID
        )
    )


async def show_quota_recovery_message():

    await send_llm_key_settings()

    await cl.Message(
        content=(
            "The shared free LLM quota is exhausted. "
            "Open chat settings, add your Gemini or Groq API key, "
            "then click retry. I will continue from the saved progress."
        ),
        actions=[
            cl.Action(
                name=RETRY_ACTION_NAME,
                payload={},
                label="Retry with my key",
                icon="refresh-cw"
            )
        ]
    ).send()


async def run_research_workflow(
    user_request: str,
    resume_state: dict | None = None
):

    status = cl.Message(
        content=(
            "Resuming research..."
            if resume_state
            else "Starting research..."
        )
    )

    await status.send()

    initial_state = (
        prepare_resume_state(
            resume_state
        )
        if resume_state
        else build_initial_state(
            user_request
        )
    )

    try:

        status.content = (
            "Planning and executing research..."
        )

        await status.update()

        print("\n=== BEFORE GRAPH INVOCATION ===")

        result = copy.deepcopy(
            initial_state
        )

        with use_session_llm_keys(
            get_session_llm_keys()
        ):

            stream = planner_graph.stream(
                initial_state,
                stream_mode="updates"
            )

            workflow_step = cl.Step(name="ACE Research Pipeline")
            await workflow_step.send()

            while True:

                update = await asyncio.to_thread(
                    next_stream_update,
                    stream
                )

                if update is STREAM_DONE:
                    break

                for node_name, node_update in update.items():

                    node_data = (
                        node_update
                        if isinstance(
                            node_update,
                            dict
                        )
                        else {}
                    )

                    if node_data:

                        result.update(
                            node_data
                        )

                    if node_name == "planner":
                        planner_step = cl.Step(
                            name="Planning Research Tasks",
                            parent_id=workflow_step.id
                        )
                        await planner_step.send()

                        tasks_list = "\n".join(
                            [
                                f"- [ ] {todo.task}"
                                for todo in result.get(
                                    "todos",
                                    []
                                )
                            ]
                        )
                        planner_step.output = (
                            f"Generated research plan:\n\n{tasks_list}"
                        )
                        await planner_step.update()

                    elif node_name == "executor":
                        task_name = node_data.get("current_task")
                        if task_name:
                            completed = sum(
                                1
                                for todo in result.get("todos", [])
                                if todo.status in {"completed", "failed"}
                            )
                            total = len(result.get("todos", []))

                            selected_agent = choose_agent(
                                result.get("user_request"),
                                task_name
                            )

                            task_step = cl.Step(
                                name=(
                                    f"Task {completed}/{total}: "
                                    f"{task_name}"
                                ),
                                parent_id=workflow_step.id
                            )
                            await task_step.send()

                            filename = task_name.lower()
                            filename = re.sub(r"[^a-z0-9\s]", "", filename)
                            filename = "_".join(filename.split()[:5]) + ".md"
                            file_content = result.get("files", {}).get(
                                filename,
                                "No notes generated."
                            )

                            task_step.output = (
                                f"**Assigned Agent**: `{selected_agent}`\n"
                                f"**Output File**: `{filename}`\n\n"
                                f"### Research Notes\n"
                                f"{file_content}"
                            )
                            await task_step.update()

                    elif node_name == "reflection":
                        decision = result.get("reflection_decision")
                        reason = result.get("reflection_reason")

                        reflection_step = cl.Step(
                            name=f"Reflection Decision: {decision}",
                            parent_id=workflow_step.id
                        )
                        await reflection_step.send()

                        reflection_step.output = (
                            f"### Analysis Coverage Evaluation\n\n{reason}"
                        )
                        await reflection_step.update()

                    elif node_name == "replanner":
                        new_todos = [
                            todo.task
                            for todo in result.get("todos", [])[7:]
                        ]

                        replanner_step = cl.Step(
                            name="Re-planning Follow-up Tasks",
                            parent_id=workflow_step.id
                        )
                        await replanner_step.send()

                        tasks_list = "\n".join(
                            [f"- [ ] {task}" for task in new_todos]
                        )
                        replanner_step.output = (
                            "Reflection determined information was insufficient. "
                            "Generated follow-up tasks:\n\n"
                            f"{tasks_list}"
                        )
                        await replanner_step.update()

                    elif node_name == "synthesizer":
                        synthesizer_step = cl.Step(
                            name="Synthesizing Final Report",
                            parent_id=workflow_step.id
                        )
                        await synthesizer_step.send()
                        synthesizer_step.output = (
                            "Compiling all research notes and writing the final report..."
                        )
                        await synthesizer_step.update()

                    elif node_name == "judge":
                        judge_step = cl.Step(
                            name="Evaluating Report Quality",
                            parent_id=workflow_step.id
                        )
                        await judge_step.send()
                        judge_step.output = (
                            "Running final evaluator on report completeness, "
                            "accuracy, and clarity..."
                        )
                        await judge_step.update()

                    message_text = progress_message(
                        node_name,
                        result
                    )

                    if message_text:

                        status.content = message_text

                        await status.update()

        clear_resume_state()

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
                "# Final Report\n\n"
                f"{final_report}"
            )
        ).send()

        await cl.Message(
            content=(
                "# Report Evaluation\n\n"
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

            store_resume_state(
                user_request,
                result
            )

            status.content = (
                "Research paused because all configured LLM providers "
                "are currently out of quota. Your progress has been saved."
            )

            await status.update()
            await show_quota_recovery_message()

            return

        try:
            await status.remove()
        except Exception:
            pass

        await cl.Message(
            content=(
                "Runtime Error\n\n"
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
                "Unexpected Error\n\n"
                f"{str(e)}"
            )
        ).send()


@cl.on_chat_start
async def start():

    clear_resume_state()
    await send_llm_key_settings()

    await cl.Message(
        content=(
            "Autonomous Cognitive Engine\n\n"
            "Enter a research topic and I will:\n"
            "- Plan research tasks\n"
            "- Perform web research\n"
            "- Analyze findings\n"
            "- Reflect on coverage\n"
            "- Generate a final report\n"
            "- Evaluate report quality\n\n"
            "Optional: add your Gemini or Groq API key in chat settings "
            "if the shared free quota runs out."
        )
    ).send()


@cl.on_settings_update
async def update_settings(settings):


    settings = settings or {}
    save_session_llm_keys(
        settings.get(
            GEMINI_SETTING_ID
        ),
        settings.get(
            GROQ_SETTING_ID
        )
    )


@cl.action_callback(RETRY_ACTION_NAME)
async def retry_with_session_key(action):

    if not has_session_llm_key():
        await cl.Message(
            content=(
                "Add a Gemini or Groq API key in chat settings first, "
                "then click retry again."
            )
        ).send()
        return

    user_request = cl.user_session.get(
        RESUME_REQUEST_SESSION_KEY
    )

    resume_state = cl.user_session.get(
        RESUME_STATE_SESSION_KEY
    )

    if not user_request or not resume_state:
        await cl.Message(
            content="No paused research run is available to resume."
        ).send()
        return

    await action.remove()

    await cl.Message(
        content="Resuming with your session API key..."
    ).send()

    await run_research_workflow(
        user_request,
        resume_state=resume_state
    )


@cl.on_message
async def main(message: cl.Message):

    clear_resume_state()

    await run_research_workflow(
        message.content
    )



