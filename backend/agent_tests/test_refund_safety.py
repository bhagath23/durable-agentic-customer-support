from unittest.mock import patch, MagicMock

import pytest

from app.agent.nodes import (
    check_refund_eligibility,
    execute_refund_node,
)


# ==================================================
# REFUND ELIGIBILITY
# ==================================================

@pytest.mark.parametrize(
    "payment_status, shipping_status, expected",
    [
        ("successful", "processing", True),
        ("successful", "shipped", False),
        ("successful", "delivered", False),
        ("failed", "processing", False),
        ("pending", "processing", False),
    ]
)
def test_refund_eligibility(
    payment_status,
    shipping_status,
    expected
):

    order = MagicMock()

    order.order_status = "confirmed"
    order.payment_status = payment_status
    order.shipping_status = shipping_status

    with patch(
        "app.agent.nodes.SessionLocal"
    ) as mock_session:

        db = mock_session.return_value

        db.query.return_value.filter.return_value.first.return_value = order

        result = check_refund_eligibility({
            "customer_id": 1,
            "order_id": 27
        })

        db.close.assert_called_once()

    assert result["refund_eligible"] is expected


# ==================================================
# ORDER NOT FOUND
# ==================================================

def test_refund_order_not_found():

    with patch(
        "app.agent.nodes.SessionLocal"
    ) as mock_session:

        db = mock_session.return_value

        db.query.return_value.filter.return_value.first.return_value = None

        result = check_refund_eligibility({
            "customer_id": 1,
            "order_id": 99999
        })

    assert result["refund_eligible"] is False


# ==================================================
# REFUND WITHOUT HUMAN APPROVAL
# ==================================================

@pytest.mark.parametrize(
    "approval_status",
    ["rejected", "pending", None]
)
def test_refund_without_approval(approval_status):

    with patch(
        "app.agent.nodes.execute_refund"
    ) as mock_refund:

        result = execute_refund_node({
            "order_id": 27,
            "approval_status": approval_status
        })

        mock_refund.assert_not_called()

    assert result["refund_status"] == "rejected"


# ==================================================
# APPROVAL MISSING FROM DATABASE
# ==================================================

def test_missing_persisted_approval():

    with patch(
        "app.agent.nodes.SessionLocal"
    ) as mock_session, patch(
        "app.agent.nodes.execute_refund"
    ) as mock_refund:

        db = mock_session.return_value

        db.query.return_value.filter.return_value.first.return_value = None

        with pytest.raises(
            ValueError,
            match="Valid refund approval not found"
        ):

            execute_refund_node({
                "order_id": 27,
                "approval_id": 1,
                "approval_status": "approved"
            })

        mock_refund.assert_not_called()


# ==================================================
# SUCCESSFUL APPROVED REFUND
# ==================================================

def test_approved_refund_execution():

    approval = MagicMock()
    approval.approval_status = "approved"

    refund = MagicMock()
    refund.refund_id = 10
    refund.status = "succeeded"

    with patch(
        "app.agent.nodes.SessionLocal"
    ) as mock_session, patch(
        "app.agent.nodes.execute_refund",
        return_value=refund
    ) as mock_refund:

        db = mock_session.return_value

        db.query.return_value.filter.return_value.first.return_value = approval

        result = execute_refund_node({
            "order_id": 27,
            "approval_id": 1,
            "approval_status": "approved",
            "refund_reason": "Customer requested refund"
        })

        mock_refund.assert_called_once_with(
            db=db,
            order_id=27,
            reason="Customer requested refund",
            approval_status="approved"
        )

    assert result["refund_id"] == 10
    assert result["refund_status"] == "succeeded"