from unittest.mock import patch

import pytest

from app.agent.nodes import (
    classify_request,
    IssueClassification,
)


# ==================================================
# TEST CASES
# ==================================================

TEST_CASES = [
    (
        "Where is my order?",
        "order_status",
        "internal",
    ),
    (
        "Why did my payment fail?",
        "payment_issue",
        "internal",
    ),
    (
        "I want a refund for my order.",
        "refund_request",
        "internal",
    ),
    (
        "When will my package arrive?",
        "delivery_issue",
        "internal",
    ),
    (
        "Are there shipping disruptions in India today?",
        "delivery_issue",
        "web",
    ),
    (
        "My order is delayed. Check whether public shipping disruptions explain it.",
        "delivery_issue",
        "both",
    ),
    (
        "Hello, how are you?",
        "general",
        "internal",
    ),
]


# ==================================================
# MOCKED UNIT TESTS
# ==================================================

@pytest.mark.parametrize(
    "message, expected_issue, expected_mode",
    TEST_CASES
)
def test_classification_unit(
    message,
    expected_issue,
    expected_mode
):

    mocked_result = IssueClassification(
        issue_type=expected_issue,
        search_mode=expected_mode,
        web_search_query=""
    )

    with patch(
        "app.agent.nodes.structured_llm.invoke",
        return_value=mocked_result
    ):

        result = classify_request({
            "customer_message": message
        })

    assert result["issue_type"] == expected_issue

    assert result["search_mode"] == expected_mode

    assert result["web_search_required"] == (
        expected_mode in ["web", "both"]
    )


# ==================================================
# REFUND ROUTING SAFETY TEST
# ==================================================

def test_refund_forces_internal_search():

    mocked_result = IssueClassification(
        issue_type="refund_request",
        search_mode="web",
        web_search_query="Refund information"
    )

    with patch(
        "app.agent.nodes.structured_llm.invoke",
        return_value=mocked_result
    ):

        result = classify_request({
            "customer_message": "I want a refund."
        })

    assert result["search_mode"] == "internal"

    assert result["web_search_required"] is False


# ==================================================
# REAL LLM EVALUATION TESTS
# ==================================================

@pytest.mark.integration
@pytest.mark.evaluation
@pytest.mark.parametrize(
    "message, expected_issue, expected_mode",
    TEST_CASES
)
def test_real_llm_classification(
    message,
    expected_issue,
    expected_mode
):

    result = classify_request({
        "customer_message": message
    })

    assert result["issue_type"] == expected_issue

    assert result["search_mode"] == expected_mode