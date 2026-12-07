import pytest

from app.agent.nodes import route_request

from app.agent.graph import (
    route_after_classification,
    route_after_web_search,
    route_after_internal_investigation,
    route_refund_approval,
    route_approval_decision,
)


# ==================================================
# INTERNAL ROUTING
# ==================================================

@pytest.mark.parametrize(
    "issue_type, expected_route",
    [
        ("order_status", "order"),
        ("payment_issue", "payment"),
        ("delivery_issue", "delivery"),
        ("refund_request", "refund"),
        ("general", "general"),
    ]
)
def test_internal_routing(issue_type, expected_route):

    result = route_request({
        "issue_type": issue_type
    })

    assert result == expected_route


# ==================================================
# SEARCH MODE ROUTING
# ==================================================

@pytest.mark.parametrize(
    "search_mode, expected_route",
    [
        ("internal", "delivery"),
        ("web", "web_search"),
        ("both", "web_search"),
    ]
)
def test_search_mode_routing(search_mode, expected_route):

    result = route_after_classification({
        "issue_type": "delivery_issue",
        "search_mode": search_mode
    })

    assert result == expected_route


# ==================================================
# ROUTING AFTER WEB SEARCH
# ==================================================

@pytest.mark.parametrize(
    "search_mode, expected_route",
    [
        ("web", "web_response"),
        ("both", "delivery"),
    ]
)
def test_routing_after_web_search(
    search_mode,
    expected_route
):

    result = route_after_web_search({
        "issue_type": "delivery_issue",
        "search_mode": search_mode
    })

    assert result == expected_route


# ==================================================
# COMBINED RESPONSE ROUTING
# ==================================================

@pytest.mark.parametrize(
    "search_mode, expected_route",
    [
        ("internal", "end"),
        ("both", "combined_response"),
    ]
)
def test_routing_after_internal_investigation(
    search_mode,
    expected_route
):

    result = route_after_internal_investigation({
        "search_mode": search_mode
    })

    assert result == expected_route


# ==================================================
# REFUND ELIGIBILITY ROUTING
# ==================================================

@pytest.mark.parametrize(
    "eligible, expected_route",
    [
        (True, "approval"),
        (False, "end"),
    ]
)
def test_refund_eligibility_routing(
    eligible,
    expected_route
):

    result = route_refund_approval({
        "refund_eligible": eligible
    })

    assert result == expected_route


# ==================================================
# HUMAN APPROVAL ROUTING
# ==================================================

@pytest.mark.parametrize(
    "decision, expected_route",
    [
        ("approved", "execute"),
        ("rejected", "rejected"),
        (None, "rejected"),
    ]
)
def test_approval_decision_routing(
    decision,
    expected_route
):

    result = route_approval_decision({
        "approval_status": decision
    })

    assert result == expected_route