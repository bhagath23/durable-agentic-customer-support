from pydantic import BaseModel, ConfigDict

from app.schemas.order import OrderResponse


class CustomerOrdersResponse(BaseModel):
    customer_id: int
    total_orders: int
    orders: list[OrderResponse]

    model_config = ConfigDict(from_attributes=True)