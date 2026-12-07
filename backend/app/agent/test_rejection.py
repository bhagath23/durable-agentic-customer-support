from uuid import uuid4

from langgraph.types import Command
from app.agent.graph import support_graph


config = {
    "configurable": {
        "thread_id": str(uuid4())
    }
}

result = support_graph.invoke(
    {
        "customer_message": "I want a refund for my order.",
        "customer_id": 1,
        "order_id": 1
    },
    config=config
)

result = support_graph.invoke(
    Command(resume="rejected"),
    config=config
)

print("Approval:", result.get("approval_status"))
print("Refund status:", result.get("refund_status"))
print("Response:", result.get("response"))
print("Graph completed:", support_graph.get_state(config).next == ())