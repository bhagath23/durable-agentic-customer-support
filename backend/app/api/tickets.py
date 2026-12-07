from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import Customer, Ticket
from app.schemas.ticket import TicketResponse
from app.security.dependencies import get_current_customer


router = APIRouter(
    prefix="/tickets",
    tags=["Tickets"]
)


@router.get("/{ticket_id}", response_model=TicketResponse)
def get_ticket(
    ticket_id: int,
    customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):

    ticket = (
        db.query(Ticket)
        .filter(
            Ticket.ticket_id == ticket_id,
            Ticket.customer_id == customer.customer_id
        )
        .first()
    )

    if ticket is None:

        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    return ticket