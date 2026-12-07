
from app.database.connection import SessionLocal
from app.services.refund_service import execute_refund


db = SessionLocal()

try:
    # Test 1: Reject execution without approval.
    try:
        execute_refund(
            db=db,
            order_id=1,
            reason="Customer requested a refund",
            approval_status="rejected"
        )
    except ValueError as error:
        print("Test 1 - Approval enforcement:", error)

    # Test 2: Execute an approved refund.
    refund1 = execute_refund(
        db=db,
        order_id=1,
        reason="Customer requested a refund",
        approval_status="approved"
    )

    print("\nTest 2 - Refund created")
    print("Refund ID:", refund1.refund_id)
    print("Amount:", refund1.amount)
    print("Status:", refund1.status)

    # Test 3: Repeat the same request.
    refund2 = execute_refund(
        db=db,
        order_id=1,
        reason="Customer requested a refund",
        approval_status="approved"
    )

    print("\nTest 3 - Duplicate prevention")
    print("First refund ID:", refund1.refund_id)
    print("Second refund ID:", refund2.refund_id)
    print("Same refund:", refund1.refund_id == refund2.refund_id)

finally:
    db.close()
