
from uuid import uuid4

from langgraph.types import Command

from app.agent.graph import support_graph
from app.database.connection import SessionLocal
from app.database.models import Approval, Refund


# Use the eligible test order created earlier.
ORDER_ID = 27
CUSTOMER_ID = 1

# Each test execution gets a fresh LangGraph conversation.
config = {
    "configurable": {
        "thread_id": str(uuid4())
    }
}


def main():

    print("\n===== REFUND INVESTIGATION =====")

    # 1. Start the workflow.
    result = support_graph.invoke(
        {
            "customer_message": "I want a refund for my order.",
            "customer_id": CUSTOMER_ID,
            "order_id": ORDER_ID
        },
        config=config
    )

    print("Refund eligible:", result.get("refund_eligible"))
    print("Reason:", result.get("refund_reason"))

    if not result.get("refund_eligible"):
        print("Refund is not eligible. Workflow stopped.")
        return

    # 2. Verify that LangGraph paused for approval.
    snapshot = support_graph.get_state(config)

    print("\n===== APPROVAL PAUSE =====")
    print("Paused at:", snapshot.next)

    if not snapshot.tasks or not snapshot.tasks[0].interrupts:
        print("ERROR: No human approval interrupt found.")
        return

    approval_request = snapshot.tasks[0].interrupts[0].value

    approval_id = approval_request["approval_id"]

    print("Approval request:", approval_request)

    # 3. Verify pending approval in PostgreSQL.
    db = SessionLocal()

    try:
        approval = db.query(Approval).filter(
            Approval.approval_id == approval_id
        ).first()

        if approval is None:
            raise ValueError("Approval record not found.")

        print("\n===== PENDING APPROVAL =====")
        print("Approval ID:", approval.approval_id)
        print("Order ID:", approval.order_id)
        print("Status:", approval.approval_status)

        if approval.approval_status != "pending":
            raise ValueError("Approval is not pending.")

    finally:
        db.close()

    # 4. Simulate human approval and resume the graph.
    print("\n===== HUMAN APPROVAL =====")

    #result = support_graph.invoke(
        #Command(resume="approved"),
        #config=config
    #)

    print("Approval decision:", result.get("approval_status"))
    print("Refund ID:", result.get("refund_id"))
    print("Refund status:", result.get("refund_status"))
    print("Response:", result.get("response"))

    # 5. Verify final approval audit record and refund.
    db = SessionLocal()

    try:
        approval = db.query(Approval).filter(
            Approval.approval_id == approval_id
        ).first()

        refund = db.query(Refund).filter(
            Refund.order_id == ORDER_ID
        ).first()

        print("\n===== FINAL APPROVAL AUDIT =====")
        print("Approval ID:", approval.approval_id)
        print("Reviewer:", approval.reviewer_id)
        print("Decision:", approval.approval_status)
        print("Reviewed at:", approval.reviewed_at)

        print("\n===== REFUND RECORD =====")

        if refund:
            print("Refund ID:", refund.refund_id)
            print("Amount:", refund.amount)
            print("Status:", refund.status)
        else:
            print("ERROR: Refund record not found.")

    finally:
        db.close()


if __name__ == "__main__":
    main()
