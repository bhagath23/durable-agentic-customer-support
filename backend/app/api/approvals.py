import logging
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from langgraph.types import Command

from app.database.connection import get_db
from app.database.models import Approval, Refund, Admin

from app.security.dependencies import get_current_admin

from app.services.approval_service import update_approval
from app.agent.graph import support_graph
from app.services.chat_history_service import update_assistant_message


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/approvals",
    tags=["Approvals"]
)


# ============================================================
# REQUEST SCHEMA
# ============================================================

class ApprovalReviewRequest(BaseModel):

    decision: Literal["approved", "rejected"]


# ============================================================
# GET PENDING APPROVALS
# ============================================================

@router.get("/pending")
def get_pending_approvals(
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):

    approvals = (
        db.query(Approval)
        .filter(Approval.approval_status == "pending")
        .order_by(Approval.created_at.desc())
        .all()
    )

    return [
        {
            "approval_id": approval.approval_id,
            "order_id": approval.order_id,
            "thread_id": approval.thread_id,
            "proposed_action": approval.proposed_action,
            "status": approval.approval_status,
            "created_at": approval.created_at
        }
        for approval in approvals
    ]


# ============================================================
# GET APPROVAL HISTORY
# ============================================================

@router.get("/history")
def get_approval_history(
    status: Literal["all", "approved", "rejected"] = "all",
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):

    query = db.query(Approval).filter(
        Approval.approval_status.in_(
            ["approved", "rejected"]
        )
    )

    if status != "all":

        query = query.filter(
            Approval.approval_status == status
        )

    total = query.count()

    approvals = (
        query
        .order_by(
            Approval.reviewed_at.desc(),
            Approval.approval_id.desc()
        )
        .offset(offset)
        .limit(limit)
        .all()
    )

    approved_order_ids = {
        approval.order_id
        for approval in approvals
        if approval.approval_status == "approved"
    }

    refunds = []

    if approved_order_ids:

        refunds = (
            db.query(Refund)
            .filter(
                Refund.order_id.in_(approved_order_ids)
            )
            .order_by(Refund.refund_id.desc())
            .all()
        )

    refunds_by_order = {}

    for refund in refunds:

        refunds_by_order.setdefault(
            refund.order_id,
            refund
        )

    history = []

    for approval in approvals:

        refund = None

        if approval.approval_status == "approved":

            refund = refunds_by_order.get(
                approval.order_id
            )

        history.append({

            "approval_id": approval.approval_id,

            "order_id": approval.order_id,

            "thread_id": approval.thread_id,

            "proposed_action": approval.proposed_action,

            "reviewer_id": approval.reviewer_id,

            "status": approval.approval_status,

            "created_at": approval.created_at,

            "reviewed_at": approval.reviewed_at,

            "refund_id": (
                refund.refund_id
                if refund else None
            ),

            "refund_status": (
                refund.status
                if refund else None
            ),

            "refund_amount": (
                refund.amount
                if refund else None
            )

        })

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "history": history
    }


# ============================================================
# REVIEW APPROVAL
# ============================================================

@router.post("/{approval_id}/review")
def review_approval(
    approval_id: int,
    request: ApprovalReviewRequest,
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):

    # Reviewer identity comes from the authenticated admin.

    reviewer_id = str(admin.admin_id)

    approval = (
        db.query(Approval)
        .filter(Approval.approval_id == approval_id)
        .with_for_update()
        .first()
    )

    if approval is None:

        raise HTTPException(
            status_code=404,
            detail="Approval request not found."
        )

    if approval.approval_status != "pending":

        raise HTTPException(
            status_code=400,
            detail="This approval has already been reviewed."
        )

    thread_id = approval.thread_id

    try:

        update_approval(
            db=db,
            approval_id=approval_id,
            reviewer_id=reviewer_id,
            decision=request.decision
        )

        # Resume the interrupted LangGraph workflow.

        config = {
            "configurable": {
                "thread_id": thread_id
            }
        }

        result = support_graph.invoke(
            Command(resume=request.decision),
            config=config
        )

    except ValueError as error:

        db.rollback()

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        db.rollback()

        logger.exception(
            "Failed to process approval %s",
            approval_id
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Unable to complete the approval workflow. "
                "Check the approval status before retrying."
            )
        )


    # ========================================================
    # SYNCHRONIZE CUSTOMER CHAT HISTORY
    # ========================================================

    response = result.get("response", "")

    metadata = {

        "thread_id": thread_id,

        "status": "completed",

        "approval_id": approval_id,

        "approval_status": request.decision,

        "refund_id": result.get("refund_id"),

        "refund_status": result.get("refund_status"),

        "issue_type": result.get("issue_type"),

        "search_mode": result.get("search_mode"),

        "order_status": result.get("order_status"),

        "payment_status": result.get("payment_status"),

        "shipping_status": result.get("shipping_status"),

        "response": response

    }

    history_saved = False

    try:

        message = update_assistant_message(

            db=db,

            thread_id=thread_id,

            content=response,

            metadata=metadata

        )

        history_saved = message is not None

    except Exception:

        db.rollback()

        logger.exception(
            "Unable to synchronize chat history for thread %s",
            thread_id
        )

        # Do not retry the refund execution.
        # The approval workflow has already completed.


    return {

        "message": "Approval decision processed.",

        "approval_id": approval_id,

        "reviewer_id": reviewer_id,

        "decision": request.decision,

        "refund_status": result.get("refund_status"),

        "refund_id": result.get("refund_id"),

        "response": response,

        "history_saved": history_saved

    }