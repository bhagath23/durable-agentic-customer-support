from pydantic import BaseModel, ConfigDict


class OrderResponse(BaseModel):
    order_id: int
    customer_id: int
    amount: float
    order_status: str
    payment_status: str
    shipping_status: str

    model_config = ConfigDict(from_attributes=True)