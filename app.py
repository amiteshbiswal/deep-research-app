import streamlit as st

from graphs.planner_graph import (
    planner_graph
)

st.set_page_config(
    page_title="Autonomous Cognitive Engine",
    layout="wide"
)

st.title(
    "🚀 Autonomous Cognitive Engine"
)

st.write(
    """
Enter a research topic and the system will:

- Plan research tasks
- Perform web research
- Analyze findings
- Reflect on coverage
- Replan if necessary
- Generate a final report
- Evaluate report quality
"""
)

topic = st.text_area(
    "Research Topic"
)

if st.button(
    "Start Research"
):

    if not topic.strip():

        st.warning(
            "Please enter a topic."
        )

    else:

        with st.spinner(
            "Running research workflow..."
        ):

            initial_state = {

                "user_request": topic,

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

                result = planner_graph.invoke(
                    initial_state
                )

                st.success(
                    "Research completed."
                )

                st.subheader(
                    "📄 Final Report"
                )

                st.markdown(
                    result.get(
                        "final_report",
                        "No report generated."
                    )
                )

                st.subheader(
                    "⚖️ Evaluation"
                )

                st.markdown(
                    result.get(
                        "evaluation",
                        "No evaluation generated."
                    )
                )

            except Exception as e:

                st.error(
                    f"Error: {str(e)}"
                )