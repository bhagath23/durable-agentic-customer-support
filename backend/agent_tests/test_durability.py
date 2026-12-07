from typing import TypedDict
from uuid import uuid4

import pytest

from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command

from app.agent.checkpointer import checkpointer


pytestmark = pytest.mark.integration


class DurableState(TypedDict, total=False):
    message: str
    response: str
    approval_status: str
    processed: bool


# ==================================================
# TEST NODES
# ==================================================

def prepare_request(state):

    return {
        "response": "Request prepared.",
        "processed": False
    }


def approval_node(state):

    decision = interrupt({
        "message": "Human approval required."
    })

    return {
        "approval_status": decision
    }


def process_request(state):

    approved = state.get("approval_status") == "approved"

    return {
        "processed": approved,
        "response": (
            "Request processed."
            if approved
            else "Request rejected."
        )
    }


# ==================================================
# BUILD DURABLE GRAPH
# ==================================================

def build_durable_graph():

    builder = StateGraph(DurableState)

    builder.add_node("prepare", prepare_request)
    builder.add_node("approval", approval_node)
    builder.add_node("process", process_request)

    builder.add_edge(START, "prepare")
    builder.add_edge("prepare", "approval")
    builder.add_edge("approval", "process")
    builder.add_edge("process", END)

    return builder.compile(checkpointer=checkpointer)


# ==================================================
# UNIQUE TEST THREAD
# ==================================================

@pytest.fixture
def config():

    thread_id = f"durability-test-{uuid4()}"

    yield {
        "configurable": {
            "thread_id": thread_id
        }
    }

    checkpointer.delete_thread(thread_id)


# ==================================================
# CHECKPOINT PERSISTENCE
# ==================================================

def test_checkpoint_persistence(config):

    graph = build_durable_graph()

    graph.invoke(
        {"message": "Test request"},
        config=config
    )

    snapshot = graph.get_state(config)

    assert snapshot.values["message"] == "Test request"
    assert snapshot.values["response"] == "Request prepared."
    assert snapshot.values["processed"] is False
    assert "approval" in snapshot.next


# ==================================================
# HUMAN INTERRUPT
# ==================================================

def test_human_interrupt(config):

    graph = build_durable_graph()

    result = graph.invoke(
        {"message": "Refund request"},
        config=config
    )

    assert "__interrupt__" in result
    assert result["processed"] is False


# ==================================================
# RESUME AFTER APPROVAL
# ==================================================

def test_resume_after_approval(config):

    graph = build_durable_graph()

    graph.invoke(
        {"message": "Refund request"},
        config=config
    )

    result = graph.invoke(
        Command(resume="approved"),
        config=config
    )

    assert result["approval_status"] == "approved"
    assert result["processed"] is True
    assert result["response"] == "Request processed."


# ==================================================
# RESUME AFTER REJECTION
# ==================================================

def test_resume_after_rejection(config):

    graph = build_durable_graph()

    graph.invoke(
        {"message": "Refund request"},
        config=config
    )

    result = graph.invoke(
        Command(resume="rejected"),
        config=config
    )

    assert result["approval_status"] == "rejected"
    assert result["processed"] is False
    assert result["response"] == "Request rejected."


# ==================================================
# RECOVERY USING NEW GRAPH INSTANCE
# ==================================================

def test_recovery_after_graph_recreation(config):

    original_graph = build_durable_graph()

    original_graph.invoke(
        {"message": "Recover this request"},
        config=config
    )

    del original_graph

    # Create a new graph instance.
    recovered_graph = build_durable_graph()

    snapshot = recovered_graph.get_state(config)

    assert snapshot.values["message"] == "Recover this request"
    assert "approval" in snapshot.next

    result = recovered_graph.invoke(
        Command(resume="approved"),
        config=config
    )

    assert result["processed"] is True
    assert result["response"] == "Request processed."


# ==================================================
# THREAD ISOLATION
# ==================================================

def test_thread_isolation(config):

    graph = build_durable_graph()

    second_thread_id = f"durability-test-{uuid4()}"

    second_config = {
        "configurable": {
            "thread_id": second_thread_id
        }
    }

    try:

        graph.invoke(
            {"message": "Customer A"},
            config=config
        )

        graph.invoke(
            {"message": "Customer B"},
            config=second_config
        )

        first_state = graph.get_state(config)
        second_state = graph.get_state(second_config)

        assert first_state.values["message"] == "Customer A"
        assert second_state.values["message"] == "Customer B"

    finally:

        checkpointer.delete_thread(second_thread_id)