from uuid import uuid4

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database.models import (
    Customer,
    Conversation,
    ChatMessage
)


# ============================================================
# CREATE CONVERSATION
# ============================================================

def create_conversation(
    db: Session,
    customer_id: int,
    title: str = "New Conversation"
):

    customer = (
        db.query(Customer)
        .filter(Customer.customer_id == customer_id)
        .first()
    )

    if customer is None:
        raise ValueError("Customer not found.")

    conversation = Conversation(
        conversation_id=str(uuid4()),
        customer_id=customer_id,
        title=title[:200]
    )

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return conversation


# ============================================================
# GET CONVERSATION
# ============================================================

def get_conversation(
    db: Session,
    conversation_id: str,
    customer_id: int
):

    conversation = (
        db.query(Conversation)
        .filter(
            Conversation.conversation_id == conversation_id,
            Conversation.customer_id == customer_id
        )
        .first()
    )

    if conversation is None:
        raise ValueError("Conversation not found.")

    return conversation


# ============================================================
# GET ALL CUSTOMER CONVERSATIONS
# ============================================================

def get_customer_conversations(
    db: Session,
    customer_id: int
):

    return (
        db.query(Conversation)
        .filter(
            Conversation.customer_id == customer_id
        )
        .order_by(
            Conversation.updated_at.desc(),
            Conversation.conversation_id
        )
        .all()
    )


# ============================================================
# SAVE CHAT MESSAGE
# ============================================================

def save_message(
    db: Session,
    conversation_id: str,
    customer_id: int,
    thread_id: str,
    role: str,
    content: str,
    metadata: dict | None = None
):

    if role not in ["user", "assistant"]:
        raise ValueError("Invalid message role.")

    conversation = get_conversation(
        db=db,
        conversation_id=conversation_id,
        customer_id=customer_id
    )

    existing_message = (
        db.query(ChatMessage)
        .filter(
            ChatMessage.thread_id == thread_id,
            ChatMessage.role == role
        )
        .first()
    )

    if existing_message:

        if existing_message.conversation_id != conversation_id:
            raise ValueError(
                "Thread belongs to another conversation."
            )

        return existing_message

    message = ChatMessage(
        conversation_id=conversation_id,
        thread_id=thread_id,
        role=role,
        content=content,
        message_metadata=metadata or {}
    )

    db.add(message)

    # Generate conversation title from the first user message.

    if (
        role == "user"
        and conversation.title == "New Conversation"
    ):

        title = " ".join(content.split())

        conversation.title = (
            title[:60] + "..."
            if len(title) > 60
            else title or "New Conversation"
        )

    conversation.updated_at = func.now()

    db.commit()
    db.refresh(message)

    return message


# ============================================================
# GET CONVERSATION MESSAGES
# ============================================================

def get_conversation_messages(
    db: Session,
    conversation_id: str,
    customer_id: int
):

    get_conversation(
        db=db,
        conversation_id=conversation_id,
        customer_id=customer_id
    )

    return (
        db.query(ChatMessage)
        .filter(
            ChatMessage.conversation_id == conversation_id
        )
        .order_by(
            ChatMessage.message_id.asc()
        )
        .all()
    )


# ============================================================
# UPDATE ASSISTANT RESPONSE
# ============================================================

def update_assistant_message(
    db: Session,
    thread_id: str,
    content: str | None = None,
    metadata: dict | None = None
):

    message = (
        db.query(ChatMessage)
        .filter(
            ChatMessage.thread_id == thread_id,
            ChatMessage.role == "assistant"
        )
        .with_for_update()
        .first()
    )

    if message is None:
        return None

    if content is not None:
        message.content = content

    if metadata is not None:

        existing_metadata = (
            message.message_metadata or {}
        )

        message.message_metadata = {
            **existing_metadata,
            **metadata
        }

    message.updated_at = func.now()

    message.conversation.updated_at = func.now()

    db.commit()
    db.refresh(message)

    return message


# ============================================================
# SERIALIZE CONVERSATION
# ============================================================

def serialize_conversation(conversation: Conversation):

    return {
        "conversation_id": conversation.conversation_id,
        "customer_id": conversation.customer_id,
        "title": conversation.title,
        "created_at": conversation.created_at,
        "updated_at": conversation.updated_at
    }


# ============================================================
# SERIALIZE CHAT MESSAGE
# ============================================================

def serialize_message(message: ChatMessage):

    return {
        "message_id": message.message_id,
        "conversation_id": message.conversation_id,
        "thread_id": message.thread_id,
        "role": message.role,
        "content": message.content,
        "metadata": message.message_metadata,
        "created_at": message.created_at,
        "updated_at": message.updated_at
    }