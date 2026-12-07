from app.agent.graph import support_graph

result = support_graph.invoke(
    {
        "customer_message": "Are there any current shipping disruptions affecting deliveries in India?",
        "customer_id": 1,
    },
    config={
        "configurable": {
            "thread_id": "web-only-test-002"
        }
    }
)

print("\nSEARCH MODE:", result.get("search_mode"))
print("\nWEB RESULTS:", result.get("web_search_results"))
print("\nFINAL ANSWER:", result.get("response"))