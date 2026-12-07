import pytest

from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.types import RetryPolicy


class TestState(TypedDict):
    response: str


# ==================================================
# TEST GRAPH BUILDER
# ==================================================

def build_test_graph(node):

    builder = StateGraph(TestState)

    builder.add_node(
        "operation",
        node,
        retry_policy=RetryPolicy(
            max_attempts=3,
            initial_interval=0.01,
            backoff_factor=2.0,
            jitter=False,
            retry_on=ConnectionError
        )
    )

    builder.add_edge(START, "operation")
    builder.add_edge("operation", END)

    return builder.compile()


# ==================================================
# SUCCESS WITHOUT RETRY
# ==================================================

def test_success_without_retry():

    attempts = 0

    def operation(state):

        nonlocal attempts
        attempts += 1

        return {"response": "Success"}

    graph = build_test_graph(operation)

    result = graph.invoke({"response": ""})

    assert attempts == 1
    assert result["response"] == "Success"


# ==================================================
# SUCCESS AFTER ONE RETRY
# ==================================================

def test_success_after_retry():

    attempts = 0

    def operation(state):

        nonlocal attempts
        attempts += 1

        if attempts == 1:
            raise ConnectionError("Temporary failure")

        return {"response": "Recovered"}

    graph = build_test_graph(operation)

    result = graph.invoke({"response": ""})

    assert attempts == 2
    assert result["response"] == "Recovered"


# ==================================================
# SUCCESS ON FINAL ATTEMPT
# ==================================================

def test_success_on_final_attempt():

    attempts = 0

    def operation(state):

        nonlocal attempts
        attempts += 1

        if attempts < 3:
            raise ConnectionError("Temporary failure")

        return {"response": "Recovered"}

    graph = build_test_graph(operation)

    result = graph.invoke({"response": ""})

    assert attempts == 3
    assert result["response"] == "Recovered"


# ==================================================
# MAXIMUM RETRIES EXHAUSTED
# ==================================================

def test_maximum_attempts_exhausted():

    attempts = 0

    def operation(state):

        nonlocal attempts
        attempts += 1

        raise ConnectionError("Service unavailable")

    graph = build_test_graph(operation)

    with pytest.raises(
        ConnectionError,
        match="Service unavailable"
    ):

        graph.invoke({"response": ""})

    assert attempts == 3


# ==================================================
# NON-RETRYABLE ERROR
# ==================================================

def test_non_retryable_error():

    attempts = 0

    def operation(state):

        nonlocal attempts
        attempts += 1

        raise ValueError("Invalid input")

    graph = build_test_graph(operation)

    with pytest.raises(
        ValueError,
        match="Invalid input"
    ):

        graph.invoke({"response": ""})

    assert attempts == 1