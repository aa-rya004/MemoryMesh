
import networkx as nx
import plotly.graph_objects as go

from database import get_all_memories


def create_memory_graph():

    memories = get_all_memories()
    graph = nx.DiGraph()

    # Group memories by subject and attribute
    grouped_memories = {}

    for memory in memories:

        subject = memory["subject"]
        attribute = memory["attribute"]
        value = memory["value"]
        status = memory["status"]

        subject_id = ("subject", subject.casefold())

        attribute_id = (
            "attribute",
            subject.casefold(),
            attribute.casefold()
        )

        value_id = ("value", memory["id"])

        graph.add_node(
            subject_id,
            label=subject,
            node_type="subject"
        )

        graph.add_node(
            attribute_id,
            label=attribute.title(),
            node_type="attribute"
        )

        graph.add_node(
            value_id,
            label=value,
            node_type="value",
            status=status,
            source=memory["source"],
            created_at=memory["created_at"],
            valid_from=memory["valid_from"],
            valid_to=memory["valid_to"]
        )

        graph.add_edge(
            subject_id,
            attribute_id,
            relation="has_attribute"
        )

        graph.add_edge(
            attribute_id,
            value_id,
            relation="has_value"
        )

        key = (subject.casefold(), attribute.casefold())

        grouped_memories.setdefault(key, []).append(
            (memory, value_id)
        )

    # Connect newer memory versions to older versions
    for versions in grouped_memories.values():

        versions.sort(
            key=lambda item: item[0]["created_at"]
        )

        for index in range(1, len(versions)):

            newer_memory, newer_id = versions[index]
            older_memory, older_id = versions[index - 1]

            graph.add_edge(
                newer_id,
                older_id,
                relation="supersedes"
            )

    return graph


def visualize_memory_graph():

    graph = create_memory_graph()

    if graph.number_of_nodes() == 0:
        print("No memories available.")
        return

    positions = nx.spring_layout(graph, seed=42)

    # Separate normal and supersedes relationships
    normal_x, normal_y = [], []
    history_x, history_y = [], []

    for source, target, details in graph.edges(data=True):

        x0, y0 = positions[source]
        x1, y1 = positions[target]

        if details["relation"] == "supersedes":
            history_x.extend([x0, x1, None])
            history_y.extend([y0, y1, None])
        else:
            normal_x.extend([x0, x1, None])
            normal_y.extend([y0, y1, None])

    normal_edges = go.Scatter(
        x=normal_x,
        y=normal_y,
        mode="lines",
        line=dict(width=2, color="gray"),
        hoverinfo="none"
    )

    history_edges = go.Scatter(
        x=history_x,
        y=history_y,
        mode="lines",
        line=dict(width=2, color="red", dash="dash"),
        hoverinfo="none"
    )

    node_x, node_y = [], []
    node_text, hover_text = [], []
    node_colors = []

    for node in graph.nodes():

        x, y = positions[node]

        node_x.append(x)
        node_y.append(y)

        details = graph.nodes[node]

        node_text.append(details["label"])

        hover = f"<b>{details['label']}</b>"

        if details["node_type"] == "subject":

            node_colors.append("blue")
            hover += "<br>Type: Subject"

        elif details["node_type"] == "attribute":

            node_colors.append("orange")
            hover += "<br>Type: Attribute"

        else:

            if details["status"] == "active":
                node_colors.append("green")
            else:
                node_colors.append("gray")

            hover += f"<br>Status: {details['status']}"
            hover += f"<br>Source: {details['source']}"
            hover += f"<br>Created: {details['created_at']}"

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
            line=dict(width=2, color="white")
        )
    )

    figure = go.Figure(
        data=[
            normal_edges,
            history_edges,
            node_trace
        ]
    )

    figure.update_layout(
        title="MemoryMesh - Temporal Knowledge Graph",
        showlegend=False,
        hovermode="closest",
        xaxis=dict(visible=False),
        yaxis=dict(visible=False)
    )

    figure.show()


if __name__ == "__main__":
    visualize_memory_graph()
