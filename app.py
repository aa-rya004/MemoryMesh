
import streamlit as st
import pandas as pd
import networkx as nx
import plotly.graph_objects as go

from database import get_all_memories
from conflict_engine import analyze_memory, apply_decision
from retrieval import retrieve_memories
from temporal_engine import get_memory_timeline
from graph import create_memory_graph


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="MemoryMesh",
    page_icon="🧠",
    layout="wide"
)


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def show_status(status):

    if status == "active":
        st.success("Active")
    else:
        st.info("Superseded")


def get_graph_color(details):

    if details["node_type"] == "subject":
        return "blue"

    elif details["node_type"] == "attribute":
        return "orange"

    elif details["status"] == "active":
        return "green"

    else:
        return "gray"


# ==================================================
# SIDEBAR NAVIGATION
# ==================================================

st.sidebar.title("🧠 MemoryMesh")
st.sidebar.caption("Conflict-Aware Long-Term AI Memory")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Add Memory",
        "Search Memories",
        "Memory History",
        "Knowledge Graph"
    ]
)


# ==================================================
# DASHBOARD
# ==================================================

if page == "Dashboard":

    st.title("🧠 MemoryMesh Dashboard")

    st.write(
        "Manage, analyze and retrieve memories "
        "with conflict-aware and temporal reasoning."
    )

    memories = get_all_memories()

    active_memories = [
        memory for memory in memories
        if memory["status"] == "active"
    ]

    historical_memories = [
        memory for memory in memories
        if memory["status"] == "superseded"
    ]

    total_memories = len(memories)

    unique_subjects = len(
        set(memory["subject"] for memory in memories)
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Memories", total_memories)
    col2.metric("Active Memories", len(active_memories))
    col3.metric("Historical Memories", len(historical_memories))
    col4.metric("Unique Subjects", unique_subjects)

    st.divider()

    if memories:

        left, right = st.columns(2)

        with left:

            st.subheader("Memory Status Distribution")

            status_df = pd.DataFrame({
                "Status": ["Active", "Superseded"],
                "Count": [
                    len(active_memories),
                    len(historical_memories)
                ]
            })

            status_df = status_df[
                status_df["Count"] > 0
            ]

            fig = go.Figure(
                data=[
                    go.Pie(
                        labels=status_df["Status"],
                        values=status_df["Count"],
                        hole=0.4
                    )
                ]
            )

            fig.update_layout(height=350)

            st.plotly_chart(
                fig,
                width="stretch"
            )

        with right:

            st.subheader("Memory Activity")

            activity_df = pd.DataFrame(memories)

            activity_df["created_at"] = pd.to_datetime(
                activity_df["created_at"]
            )

            activity_df["Date"] = (
                activity_df["created_at"].dt.date
            )

            daily_activity = (
                activity_df.groupby("Date")
                .size()
                .reset_index(name="Memories Added")
            )

            fig = go.Figure(
                data=[
                    go.Bar(
                        x=daily_activity["Date"],
                        y=daily_activity["Memories Added"]
                    )
                ]
            )

            fig.update_layout(
                height=350,
                xaxis_title="Date",
                yaxis_title="Memories Added"
            )

            st.plotly_chart(
                fig,
                width="stretch"
            )

        st.divider()

        st.subheader("Stored Memories")

        status_filter = st.selectbox(
            "Filter memories",
            ["All", "Active", "Superseded"]
        )

        filtered_memories = memories

        if status_filter == "Active":
            filtered_memories = active_memories

        elif status_filter == "Superseded":
            filtered_memories = historical_memories

        display_df = pd.DataFrame(filtered_memories)

        st.dataframe(
            display_df,
            width="stretch",
            hide_index=True
        )

        csv = display_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "Download Memories CSV",
            data=csv,
            file_name="memorymesh_memories.csv",
            mime="text/csv",
            width="stretch"
        )

    else:

        st.info(
            "No memories stored yet. Add your first memory!"
        )


# ==================================================
# ADD MEMORY
# ==================================================

elif page == "Add Memory":

    st.title("➕ Add New Memory")

    st.write(
        "Enter new information. MemoryMesh will analyze "
        "it against existing memories before saving."
    )

    with st.form("add_memory_form"):

        subject = st.text_input(
            "Subject",
            placeholder="Example: Server A"
        )

        attribute = st.text_input(
            "Attribute",
            placeholder="Example: Programming Language"
        )

        value = st.text_area(
            "Memory Value",
            placeholder="Example: Python 3.13"
        )

        source = st.text_input(
            "Source",
            value="User input"
        )

        submitted = st.form_submit_button(
            "Analyze Memory",
            width="stretch"
        )

    if submitted:

        if (
            not subject.strip()
            or not attribute.strip()
            or not value.strip()
        ):

            st.warning(
                "Please fill in all required fields."
            )

        else:

            analysis = analyze_memory(
                subject.strip(),
                attribute.strip(),
                value.strip()
            )

            st.session_state["pending_memory"] = {
                "subject": subject.strip(),
                "attribute": attribute.strip(),
                "value": value.strip(),
                "source": source.strip() or "User input",
                "analysis": analysis
            }

    pending = st.session_state.get("pending_memory")

    if pending:

        analysis = pending["analysis"]

        st.divider()
        st.subheader("Conflict Analysis")

        st.write("**Subject:**", pending["subject"])
        st.write("**Attribute:**", pending["attribute"])
        st.write("**New Value:**", pending["value"])

        decision = analysis["decision"]

        st.write("**Decision:**", decision)
        st.write("**Reason:**", analysis["reason"])

        if analysis["similarity"] is not None:

            st.metric(
                "Semantic Similarity",
                round(analysis["similarity"], 4)
            )

        if analysis["existing"]:

            st.write("**Existing Memory:**")
            st.write(analysis["existing"]["value"])

        if decision == "REJECT":

            st.warning(
                "This information is already stored. "
                "No new memory will be saved."
            )

            if st.button("Clear", width="stretch"):

                del st.session_state["pending_memory"]
                st.rerun()

        else:

            st.info(
                f"MemoryMesh recommends: {decision}. "
                "Confirm to save this memory."
            )

            col1, col2 = st.columns(2)

            with col1:

                if st.button(
                    "Confirm and Save",
                    width="stretch"
                ):

                    existing_id = None

                    if analysis["existing"]:

                        existing_id = analysis["existing"]["id"]

                    result = apply_decision(
                        pending["subject"],
                        pending["attribute"],
                        pending["value"],
                        pending["source"],
                        decision,
                        existing_id
                    )

                    st.session_state["save_result"] = result

                    del st.session_state["pending_memory"]

                    st.rerun()

            with col2:

                if st.button(
                    "Cancel",
                    width="stretch"
                ):

                    del st.session_state["pending_memory"]
                    st.rerun()

    if st.session_state.get("save_result"):

        st.success(
            st.session_state["save_result"]
        )

        if st.button("Dismiss message"):

            del st.session_state["save_result"]
            st.rerun()


# ==================================================
# SEARCH MEMORIES
# ==================================================

elif page == "Search Memories":

    st.title("🔎 Temporal-Aware Semantic Memory Search")

    st.write(
        "Ask questions in natural language to retrieve "
        "current and historical memories."
    )

    query = st.text_input(
        "Your search question",
        placeholder="What programming language does Server A currently use?"
    )

    col1, col2 = st.columns(2)

    with col1:

        top_k = st.slider(
            "Number of results",
            min_value=1,
            max_value=10,
            value=5
        )

    with col2:

        status_choice = st.selectbox(
            "Memory status",
            ["Active only", "All memories"]
        )

    if st.button(
        "🔍 Search Now",
        width="stretch"
    ):

        if not query.strip():

            st.warning(
                "Please enter a search question."
            )

        else:

            results = retrieve_memories(
                query,
                top_k=top_k,
                active_only=(status_choice == "Active only")
            )

            st.session_state["search_results"] = results
            st.session_state["last_search_query"] = query

    results = st.session_state.get("search_results")

    if results is not None:

        st.divider()

        if results:

            st.write(
                f"Found {len(results)} matching memories."
            )

            intent = results[0]["temporal_intent"]

            if intent == "historical":

                st.info(
                    "Historical intent detected. "
                    "Previous memories are prioritized."
                )

            elif intent == "current":

                st.success(
                    "Current intent detected. "
                    "Active memories are prioritized."
                )

            else:

                st.info(
                    "General search detected. "
                    "Results are ranked by semantic similarity."
                )

            for result in results:

                with st.container(border=True):

                    col1, col2 = st.columns([3, 1])

                    with col1:

                        st.markdown(
                            f"### {result['subject']}"
                        )

                        st.write(
                            "**Attribute:**",
                            result["attribute"]
                        )

                        st.write(
                            "**Value:**",
                            result["value"]
                        )

                        st.write(
                            "**Source:**",
                            result["source"]
                        )

                        st.caption(
                            f"Temporal Intent: "
                            f"{result['temporal_intent'].title()}"
                        )

                        st.caption(
                            f"Created: {result['created_at']}"
                        )

                    with col2:

                        show_status(result["status"])

                        st.metric(
                            "Similarity",
                            round(result["similarity"], 4)
                        )

                        st.metric(
                            "Relevance Score",
                            round(result["relevance_score"], 4)
                        )

        else:

            st.info("No matching memories found.")


# ==================================================
# MEMORY HISTORY
# ==================================================

elif page == "Memory History":

    st.title("🕒 Memory History")

    st.write(
        "View how information changes over time."
    )

    memories = get_all_memories()

    if not memories:

        st.info("No memory history available.")

    else:

        subjects = sorted(
            set(memory["subject"] for memory in memories)
        )

        selected_subject = st.selectbox(
            "Select Subject",
            subjects
        )

        attributes = sorted(
            set(
                memory["attribute"]
                for memory in memories
                if memory["subject"].casefold()
                == selected_subject.casefold()
            )
        )

        selected_attribute = st.selectbox(
            "Select Attribute",
            attributes
        )

        timeline = get_memory_timeline(
            selected_subject,
            selected_attribute
        )

        if timeline:

            st.subheader("Memory Timeline")

            for memory in timeline:

                with st.container(border=True):

                    st.markdown(
                        f"### Memory ID: {memory['id']}"
                    )

                    st.write(
                        "**Value:**",
                        memory["value"]
                    )

                    st.write(
                        "**Source:**",
                        memory["source"]
                    )

                    st.write(
                        "**Created:**",
                        memory["created_at"]
                    )

                    st.write(
                        "**Valid From:**",
                        memory["valid_from"]
                    )

                    st.write(
                        "**Valid To:**",
                        memory["valid_to"] or "Currently valid"
                    )

                    show_status(memory["status"])

            history_df = pd.DataFrame(timeline)

            st.download_button(
                "Download Memory History",
                data=history_df.to_csv(index=False).encode("utf-8"),
                file_name="memory_history.csv",
                mime="text/csv",
                width="stretch"
            )

        else:

            st.info(
                "No history found for this selection."
            )


# ==================================================
# KNOWLEDGE GRAPH
# ==================================================

elif page == "Knowledge Graph":

    st.title("🕸️ Temporal Knowledge Graph")

    st.write(
        "Visualize subjects, attributes, memory values "
        "and historical relationships."
    )

    graph = create_memory_graph()

    if graph.number_of_nodes() == 0:

        st.info(
            "No memories available to visualize."
        )

    else:

        # Use the SAME layout as standalone graph.py
        positions = nx.spring_layout(
            graph,
            seed=42
        )

        # ------------------------------------------
        # DRAW EDGES
        # ------------------------------------------

        edge_x = []
        edge_y = []

        history_x = []
        history_y = []

        for source, target, details in graph.edges(data=True):

            x0, y0 = positions[source]
            x1, y1 = positions[target]

            if details["relation"] == "supersedes":

                history_x.extend([x0, x1, None])
                history_y.extend([y0, y1, None])

            else:

                edge_x.extend([x0, x1, None])
                edge_y.extend([y0, y1, None])

        edge_trace = go.Scatter(
            x=edge_x,
            y=edge_y,
            mode="lines",
            line=dict(
                width=2,
                color="gray"
            ),
            hoverinfo="none"
        )

        history_trace = go.Scatter(
            x=history_x,
            y=history_y,
            mode="lines",
            line=dict(
                width=2,
                color="red",
                dash="dash"
            ),
            hoverinfo="none"
        )

        # ------------------------------------------
        # DRAW NODES
        # ------------------------------------------

        node_x = []
        node_y = []
        node_text = []
        hover_text = []
        node_colors = []

        for node in graph.nodes():

            x, y = positions[node]

            node_x.append(x)
            node_y.append(y)

            details = graph.nodes[node]

            node_text.append(details["label"])

            node_colors.append(
                get_graph_color(details)
            )

            hover = details["label"]

            if details["node_type"] == "subject":

                hover += "<br>Type: Subject"

            elif details["node_type"] == "attribute":

                hover += "<br>Type: Attribute"

            else:

                hover += (
                    f"<br>Status: {details['status']}"
                    f"<br>Source: {details.get('source', 'Unknown')}"
                    f"<br>Created: {details.get('created_at', 'Unknown')}"
                )

            hover_text.append(hover)

        node_trace = go.Scatter(
            x=node_x,
            y=node_y,
            mode="markers+text",
            text=node_text,
            textposition="top center",
            hovertext=hover_text,
            hoverinfo="text",
            marker=dict(
                size=25,
                color=node_colors,
                line=dict(
                    width=2,
                    color="white"
                )
            )
        )

        # ------------------------------------------
        # CREATE FIGURE
        # ------------------------------------------

        figure = go.Figure(
            data=[
                edge_trace,
                history_trace,
                node_trace
            ]
        )

        figure.update_layout(
            title="MemoryMesh - Temporal Knowledge Graph",
            showlegend=False,
            hovermode="closest",
            xaxis=dict(visible=False),
            yaxis=dict(visible=False),
            plot_bgcolor="rgba(230,240,248,0.8)"
        )

        # Display inside Streamlit
        st.plotly_chart(
            figure,
            width="stretch"
        )

        # ------------------------------------------
        # GRAPH LEGEND
        # ------------------------------------------

        st.divider()

        st.subheader("Graph Legend")

        col1, col2, col3, col4 = st.columns(4)

        col1.markdown("🔵 **Subject**")
        col2.markdown("🟠 **Attribute**")
        col3.markdown("🟢 **Active Memory**")
        col4.markdown("⚪ **Historical Memory**")

        st.markdown(
            "🔴 **Red dashed line:** Supersedes relationship"
        )
