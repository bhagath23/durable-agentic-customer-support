import logging
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.agent.graph import support_graph
from app.database.connection import get_db
from app.database.models import Customer, Order

from app.security.dependencies import get_current_customer

from app.services.chat_history_service import (
    create_conversation,
    get_conversation,
    get_customer_conversations,
    get_conversation_messages,
    save_message,
    update_assistant_message,
    serialize_conversation,
    serialize_message
)


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/chat",
    tags=["Customer Chat"]
)


# ============================================================
# REQUEST SCHEMA
# ============================================================

class ChatRequest(BaseModel):

    customer_message: str = Field(
        min_length=1,
        max_length=2000
    )

    order_id: int | None = Field(
        default=None,
        gt=0
    )

    conversation_id: str | None = Field(
        default=None,
        max_length=36
    )


# ============================================================
# VALIDATE ORDER OWNERSHIP
# ============================================================

def validate_order_ownership(
    db: Session,
    customer_id: int,
    order_id: int | None
):

    if order_id is None:
        return

    order = (
        db.query(Order)
        .filter(
            Order.order_id == order_id,
            Order.customer_id == customer_id
        )
        .first()
    )

    if order is None:

        raise HTTPException(
            status_code=404,
            detail="Order not found."
        )


# ============================================================
# BUILD RESPONSE
# ============================================================

def build_chat_response(
    thread_id: str,
    state: dict,
    status: str,
    response: str,
    approval_details: dict | None = None
):

    return {

        "thread_id": thread_id,

        "status": status,

        "response": response,

        "issue_type": state.get("issue_type"),

        "search_mode": state.get("search_mode"),

        "approval_details": approval_details,

        "approval_id": state.get("approval_id"),

        "approval_status": state.get("approval_status"),

        "refund_id": state.get("refund_id"),

        "refund_status": state.get("refund_status"),

        "order_status": state.get("order_status"),

        "shipping_status": state.get("shipping_status"),

        "payment_status": state.get("payment_status")

    }


# ============================================================
# CREATE CONVERSATION
# ============================================================

@router.post("/conversations", status_code=201)
def start_conversation(
    customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):

    try:

        conversation = create_conversation(
            db=db,
            customer_id=customer.customer_id
        )

        return serialize_conversation(conversation)

    except ValueError as error:

        db.rollback()

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except Exception:

        db.rollback()

        logger.exception("Unable to create conversation.")

        raise HTTPException(
            status_code=500,
            detail="Unable to create conversation."
        )


# ============================================================
# GET CUSTOMER CONVERSATIONS
# ============================================================

@router.get("/conversations")
def list_conversations(
    customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):

    conversations = get_customer_conversations(
        db=db,
        customer_id=customer.customer_id
    )

    return {

        "customer_id": customer.customer_id,

        "total": len(conversations),

        "conversations": [

            serialize_conversation(conversation)

            for conversation in conversations

        ]

    }


# ============================================================
# GET CONVERSATION MESSAGES
# ============================================================

@router.get("/conversations/{conversation_id}/messages")
def list_messages(
    conversation_id: str,
    customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):

    try:

        messages = get_conversation_messages(
            db=db,
            conversation_id=conversation_id,
            customer_id=customer.customer_id
        )

        return {

            "conversation_id": conversation_id,

            "total": len(messages),

            "messages": [

                serialize_message(message)

                for message in messages

            ]

        }

    except ValueError:

        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )


# ============================================================
# CUSTOMER CHAT
# ============================================================

@router.post("")
def chat(
    request: ChatRequest,
    customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):

    # Customer identity comes exclusively from authentication.

    customer_id = customer.customer_id


    # Validate selected order before executing the workflow.

    validate_order_ownership(
        db=db,
        customer_id=customer_id,
        order_id=request.order_id
    )


    thread_id = str(uuid4())

    config = {

        "configurable": {

            "thread_id": thread_id

        }

    }

    conversation_id = None

    state = {

        "customer_message": request.customer_message,

        "customer_id": customer_id,

        "order_id": request.order_id

    }


    # ========================================================
    # INITIALIZE CONVERSATION
    # ========================================================

    try:

        if request.conversation_id:

            conversation = get_conversation(
                db=db,
                conversation_id=request.conversation_id,
                customer_id=customer_id
            )

        else:

            conversation = create_conversation(
                db=db,
                customer_id=customer_id
            )

        conversation_id = conversation.conversation_id


        # Store the customer message.

        save_message(

            db=db,

            conversation_id=conversation_id,

            customer_id=customer_id,

            thread_id=thread_id,

            role="user",

            content=request.customer_message,

            metadata={

                "customer_id": customer_id,

                "order_id": request.order_id

            }

        )


        # Store initial assistant response.

        save_message(

            db=db,

            conversation_id=conversation_id,

            customer_id=customer_id,

            thread_id=thread_id,

            role="assistant",

            content="Your request is being processed.",

            metadata={

                "thread_id": thread_id,

                "status": "processing",

                "customer_id": customer_id,

                "order_id": request.order_id

            }

        )

    except ValueError:

        db.rollback()

        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    except Exception:

        db.rollback()

        logger.exception("Unable to initialize chat.")

        raise HTTPException(
            status_code=500,
            detail="Unable to initialize conversation."
        )


    # ========================================================
    # EXECUTE LANGGRAPH WORKFLOW
    # ========================================================

    try:

        result = support_graph.invoke(
            state,
            config=config
        )

        interrupts = result.get("__interrupt__", [])

        if interrupts:

            response_data = build_chat_response(

                thread_id=thread_id,

                state=result,

                status="approval_pending",

                response=(
                    "Your refund request requires human approval."
                ),

                approval_details=interrupts[0].value

            )

        else:

            response_data = build_chat_response(

                thread_id=thread_id,

                state=result,

                status="completed",

                response=result.get("response", "")

            )

    except Exception:

        logger.exception(
            "Customer support workflow failed: %s",
            thread_id
        )

        response_data = build_chat_response(

            thread_id=thread_id,

            state=state,

            status="failed",

            response=(
                "Unable to complete your request. "
                "Please contact customer support if the issue persists."
            )

        )


    # ========================================================
    # SAVE FINAL OR INTERRUPTED RESPONSE
    # ========================================================

    response_data["conversation_id"] = conversation_id

    try:

        message = update_assistant_message(

            db=db,

            thread_id=thread_id,

            content=response_data["response"],

            metadata=response_data

        )

        response_data["history_saved"] = message is not None

    except Exception:

        db.rollback()

        logger.exception(
            "Unable to persist assistant response: %s",
            thread_id
        )

        response_data["history_saved"] = False

    return response_data


# ============================================================
# RETRIEVE LATEST CHAT STATUS
# ============================================================

@router.get("/{thread_id}/status")
def get_chat_status(
    thread_id: str,
    customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):

    customer_id = customer.customer_id

    config = {

        "configurable": {

            "thread_id": thread_id

        }

    }

    try:

        snapshot = support_graph.get_state(config)

        state = snapshot.values

        if not state:

            raise HTTPException(
                status_code=404,
                detail="Conversation not found."
            )


        # Prevent access to another customer's workflow.

        if state.get("customer_id") != customer_id:

            raise HTTPException(
                status_code=404,
                detail="Conversation not found."
            )

        interrupts = [

            interruption

            for task in snapshot.tasks

            for interruption in task.interrupts

        ]

        errors = [

            task.error

            for task in snapshot.tasks

            if task.error

        ]

        approval_details = None

        if errors:

            status = "failed"

            response = (
                "The workflow encountered an error. "
                "Please contact customer support."
            )

        elif interrupts:

            status = "approval_pending"

            approval_details = interrupts[0].value

            response = (
                "Your refund request requires human approval."
            )

        elif snapshot.next:

            status = "processing"

            response = "Your request is being processed."

        else:

            status = "completed"

            response = state.get("response", "")


        response_data = build_chat_response(

            thread_id=thread_id,

            state=state,

            status=status,

            response=response,

            approval_details=approval_details

        )


        # Synchronize stored assistant response.

        metadata = response_data.copy()

        if approval_details is None:

            metadata.pop("approval_details", None)

        try:

            message = update_assistant_message(

                db=db,

                thread_id=thread_id,

                content=response,

                metadata=metadata

            )

            if message is not None:

                response_data["conversation_id"] = (
                    message.conversation_id
                )

        except Exception:

            db.rollback()

            logger.exception(
                "Unable to synchronize chat history: %s",
                thread_id
            )

        return response_data

    except HTTPException:

        raise

    except Exception:

        db.rollback()

        logger.exception("Unable to retrieve chat status.")

        raise HTTPException(

            status_code=500,

            detail="Unable to retrieve conversation status."

        )