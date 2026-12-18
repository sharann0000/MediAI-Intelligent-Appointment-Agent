
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from app.agents.state import AppointmentState
from app.agents.nodes import understand_request


workflow = StateGraph(AppointmentState)

workflow.add_node("understand_request", understand_request)

workflow.add_edge(START, "understand_request")
workflow.add_edge("understand_request", END)

# Enable conversation memory
memory = MemorySaver()

appointment_graph = workflow.compile(
    checkpointer=memory
)
