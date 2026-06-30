from langgraph.graph import (
    StateGraph,
    START,
    END
)

from graph.state import State

from graph.nodes import (
    extract_video_node,
    vectorstore_node,
    transcript_node,
    summary_node
)


builder = StateGraph(State)

builder.add_node(
    "extract_video_node",
    extract_video_node
)
# adding node
builder.add_node(
    "vectorstore_node",
    vectorstore_node
)

builder.add_node(
    "transcript_node",
    transcript_node
)

builder.add_node(
    "summary_node",
    summary_node
)

builder.add_edge(
    START,
    "extract_video_node"
)

builder.add_edge(
    "extract_video_node",
    "transcript_node"
)

builder.add_edge(
    "transcript_node",
    "vectorstore_node"
)

builder.add_edge(
    "vectorstore_node",
    "summary_node"
)

builder.add_edge(
    "summary_node",
    END
)

graph = builder.compile()