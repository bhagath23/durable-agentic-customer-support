from datetime import datetime
from pydantic import BaseModel, ConfigDict


class TicketResponse(BaseModel):
    ticket_id: int
    customer_id: int
    issue: str
    status: str
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)