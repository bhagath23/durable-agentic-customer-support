
from langgraph.graph import StateGraph, START, END

from app.agent.state import SupportState
from langgraph.types import RetryPolicy
from app.agent.guardrails import (
    input_guardrail_node,
    route_after_guardrail
)

from app.agent.nodes import (
    classify_request,
    route_request,
    investigate_payment,
    investigate_order,
    investigate_delivery,
    check_refund_eligibility,
    request_refund_approval,
    execute_refund_node,
    web_search_node,
    generate_web_response,
    generate_combined_response,
    general_node,
)

from app.agent.checkpointer import checkpointer


def route_after_classification(state: SupportState):
    mode = state.get("search_mode", "internal")

    if mode in ["web", "both"]:
        return "web_search"

    return route_request(state)


def route_after_web_search(state: SupportState):
    if state.get("search_mode") == "web":
        return "web_response"

    return route_request(state)


def route_after_internal_investigation(state: SupportState):
    if state.get("search_mode") == "both":
        return "combined_response"

    return "end"


def route_refund_approval(state: SupportState):
    return "approval" if state.get("refund_eligible") else "end"


def route_approval_decision(state: SupportState):
    return (
        "execute"
        if state.get("approval_status") == "approved"
        else "rejected"
    )


def refund_rejected_node(state: SupportState):
    return {
        "refund_status": "rejected",
        "response": "Your refund request was rejected during human review."
    }
retry_policy = RetryPolicy(
    max_attempts=3,
    initial_interval=1.0,
    backoff_factor=2.0,
    max_interval=10.0,
    jitter=True
)

# Create graph
builder = StateGraph(SupportState)
builder.add_node(
    "input_guardrail",
    input_guardrail_node
)
builder.add_node(
    "classify",
    classify_request,
    retry_policy=retry_policy
)

builder.add_node("payment", investigate_payment)
builder.add_node("order", investigate_order)
builder.add_node("delivery", investigate_delivery)
builder.add_node("refund", check_refund_eligibility)
builder.add_node("approval", request_refund_approval)
builder.add_node("execute_refund", execute_refund_node)
builder.add_node("refund_rejected", refund_rejected_node)
builder.add_node("web_search", web_search_node)

builder.add_node(
    "general",
    general_node,
    retry_policy=retry_policy
)

builder.add_node(
    "web_response",
    generate_web_response,
    retry_policy=retry_policy
)

builder.add_node(
    "combined_response",
    generate_combined_response,
    retry_policy=retry_policy
)

# Entry
builder.add_edge(START, "input_guardrail")

builder.add_conditional_edges(
    "input_guardrail",
    route_after_guardrail,
    {
        "classify": "classify",
        "blocked": END
    }
)
# Classification routing
builder.add_conditional_edges(
    "classify",
    route_after_classification,
    {
        "web_search": "web_search",
        "payment": "payment",
        "order": "order",
        "delivery": "delivery",
        "refund": "refund",
        "general": "general",
    }
)

# Web search routing
builder.add_conditional_edges(
    "web_search",
    route_after_web_search,
    {
        "web_response": "web_response",
        "payment": "payment",
        "order": "order",
        "delivery": "delivery",
        "refund": "refund",
        "general": "general",
    }
)

# Combine internal and external evidence
for node in ["payment", "order", "delivery"]:
    builder.add_conditional_edges(
        node,
        route_after_internal_investigation,
        {
            "combined_response": "combined_response",
            "end": END,
        }
    )

# Refund eligibility
builder.add_conditional_edges(
    "refund",
    route_refund_approval,
    {
        "approval": "approval",
        "end": END,
    }
)

# Human approval
builder.add_conditional_edges(
    "approval",
    route_approval_decision,
    {
        "execute": "execute_refund",
        "rejected": "refund_rejected",
    }
)

# Terminal nodes
builder.add_edge("general", END)
builder.add_edge("web_response", END)
builder.add_edge("combined_response", END)
builder.add_edge("execute_refund", END)
builder.add_edge("refund_rejected", END)

# Persistent PostgreSQL checkpointer
support_graph = builder.compile(checkpointer=checkpointer)
