from uuid import uuid4

from app.agent.graph import support_graph


result = support_graph.invoke(
    {
        "customer_message": (
            "My order is delayed. Check my order status "
            "and whether public shipping disruptions explain it."
        ),
        "customer_id": 1,
        "order_id": 27
    },
    config={
        "configurable": {
            "thread_id": f"both-test-{uuid4()}"
        }
    }
)


print("\nSEARCH MODE:", result.get("search_mode"))

print("\nORDER STATUS:", result.get("order_status"))

print("\nSHIPPING STATUS:", result.get("shipping_status"))

print("\nPAYMENT STATUS:", result.get("payment_status"))

print("\nWEB SEARCH ERROR:", result.get("web_search_error"))

print("\nFINAL RESPONSE:\n")

print(result.get("response"))