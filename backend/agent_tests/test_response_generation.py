from unittest.mock import patch, MagicMock

from app.agent.nodes import (
    format_sources,
    format_external_context,
    generate_web_response,
    generate_combined_response,
)


MOCK_RESULTS = {
    "results": [
        {
            "title": "Shipping Delays",
            "url": "https://example.com/shipping",
            "content": "Weather can cause delivery delays."
        }
    ]
}


# ==================================================
# SOURCE CITATION TEST
# ==================================================

def test_source_citations():

    result = format_sources({
        "web_search_results": MOCK_RESULTS
    })

    assert "Shipping Delays" in result
    assert "https://example.com/shipping" in result


# ==================================================
# DUPLICATE URL REMOVAL
# ==================================================

def test_duplicate_sources():

    source = MOCK_RESULTS["results"][0]

    result = format_sources({
        "web_search_results": {
            "results": [source, source]
        }
    })

    assert result.count(
        "https://example.com/shipping"
    ) == 1


# ==================================================
# INVALID SOURCE URL
# ==================================================

def test_invalid_source_url():

    result = format_sources({
        "web_search_results": {
            "results": [
                {
                    "title": "Invalid source",
                    "url": "javascript:alert(1)"
                }
            ]
        }
    })

    assert result == ""


# ==================================================
# EMPTY SOURCE RESULTS
# ==================================================

def test_empty_sources():

    result = format_sources({
        "web_search_results": {"results": []}
    })

    assert result == ""


# ==================================================
# EXTERNAL CONTEXT FORMATTING
# ==================================================

def test_external_context():

    result = format_external_context({
        "web_search_results": MOCK_RESULTS
    })

    assert "Shipping Delays" in result
    assert "https://example.com/shipping" in result
    assert "Weather can cause delivery delays." in result


# ==================================================
# WEB RESPONSE GENERATION
# ==================================================

def test_web_response():

    with patch("app.agent.nodes.llm") as mock_llm:

        mock_llm.invoke.return_value = MagicMock(
            content="Weather may cause shipping delays."
        )

        result = generate_web_response({
            "customer_message": "Why are shipments delayed?",
            "web_search_results": MOCK_RESULTS
        })

        mock_llm.invoke.assert_called_once()

    assert "Weather may cause shipping delays." in result["response"]
    assert "https://example.com/shipping" in result["response"]


# ==================================================
# WEB SEARCH FAILURE RESPONSE
# ==================================================

def test_web_response_failure():

    with patch("app.agent.nodes.llm") as mock_llm:

        result = generate_web_response({
            "web_search_error": "Connection failed."
        })

        mock_llm.invoke.assert_not_called()

    assert "temporarily unavailable" in result["response"]


# ==================================================
# COMBINED RESPONSE GENERATION
# ==================================================

def test_combined_response():

    with patch("app.agent.nodes.llm") as mock_llm:

        mock_llm.invoke.return_value = MagicMock(
            content=(
                "Your order is confirmed. "
                "Shipping is processing. "
                "Payment is successful."
            )
        )

        result = generate_combined_response({
            "customer_message": "Why is my order delayed?",
            "order_status": "confirmed",
            "shipping_status": "processing",
            "payment_status": "successful",
            "web_search_results": MOCK_RESULTS
        })

        mock_llm.invoke.assert_called_once()

        prompt = mock_llm.invoke.call_args.args[0]

        assert "confirmed" in prompt
        assert "processing" in prompt
        assert "successful" in prompt
        assert "Weather can cause delivery delays." in prompt

    assert "confirmed" in result["response"]
    assert "processing" in result["response"]
    assert "successful" in result["response"]
    assert "https://example.com/shipping" in result["response"]


# ==================================================
# GRACEFUL DEGRADATION
# ==================================================

def test_combined_response_web_failure():

    with patch("app.agent.nodes.llm") as mock_llm:

        result = generate_combined_response({
            "order_status": "confirmed",
            "shipping_status": "processing",
            "payment_status": "successful",
            "web_search_error": "Tavily unavailable."
        })

        mock_llm.invoke.assert_not_called()

    response = result["response"]

    assert "confirmed" in response
    assert "processing" in response
    assert "successful" in response
    assert "temporarily unavailable" in response


# ==================================================
# MISSING INTERNAL ORDER INFORMATION
# ==================================================

def test_missing_order_information():

    with patch("app.agent.nodes.llm") as mock_llm:

        result = generate_combined_response({
            "order_status": "",
            "response": "Order not found."
        })

        mock_llm.invoke.assert_not_called()

    assert result["response"] == "Order not found."