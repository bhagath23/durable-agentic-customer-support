from typing import Literal, TypedDict


class SupportState(TypedDict, total=False):
    # Customer request
    customer_message: str
    customer_id: int
    order_id: int

    # Request classification
    issue_type: Literal[
        "order_status",
        "payment_issue",
        "refund_request",
        "delivery_issue",
        "general",
    ]

    search_mode: Literal["internal", "web", "both"]
    web_search_required: bool
    web_search_query: str

    # Internal database information
    order_status: str
    shipping_status: str
    payment_status: str

    # Agent response
    response: str

    # External research
    web_search_results: dict
    web_search_error: str

    # Refund workflow
    refund_eligible: bool
    refund_reason: str
    approval_status: Literal["approved", "rejected"]
    approval_id: int
    refund_id: int
    refund_status: str
    guardrail_allowed: bool
    guardrail_category: str