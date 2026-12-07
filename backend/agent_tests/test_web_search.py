from unittest.mock import patch

from app.agent.nodes import web_search_node


MOCK_SEARCH_RESULTS = {
    "results": [
        {
            "title": "Shipping Delays",
            "url": "https://example.com/shipping",
            "content": "Weather can cause shipping delays."
        }
    ]
}


# ==================================================
# SUCCESSFUL WEB SEARCH
# ==================================================

def test_successful_web_search():

    with patch(
        "app.agent.nodes.internet_search",
        return_value=MOCK_SEARCH_RESULTS
    ) as mock_search:

        result = web_search_node({
            "web_search_query": "Shipping delays in India"
        })

        mock_search.assert_called_once_with(
            "Shipping delays in India"
        )

    assert result["web_search_results"] == MOCK_SEARCH_RESULTS
    assert result["web_search_error"] == ""


# ==================================================
# FALLBACK SEARCH QUERY
# ==================================================

def test_fallback_search_query():

    with patch(
        "app.agent.nodes.internet_search",
        return_value=MOCK_SEARCH_RESULTS
    ) as mock_search:

        result = web_search_node({
            "issue_type": "delivery_issue",
            "web_search_query": ""
        })

        mock_search.assert_called_once_with(
            "Current shipping disruptions and package delivery delays in India"
        )

    assert result["web_search_query"] != ""
    assert result["web_search_error"] == ""


# ==================================================
# MISSING SEARCH QUERY
# ==================================================

def test_missing_search_query():

    with patch(
        "app.agent.nodes.internet_search"
    ) as mock_search:

        result = web_search_node({
            "issue_type": "general",
            "web_search_query": ""
        })

        mock_search.assert_not_called()

    assert result["web_search_results"] == {}
    assert result["web_search_error"] == (
        "No public search query available."
    )


# ==================================================
# TAVILY CONNECTION FAILURE
# ==================================================

def test_web_search_connection_failure():

    with patch(
        "app.agent.nodes.internet_search",
        side_effect=ConnectionError("Connection failed")
    ):

        result = web_search_node({
            "web_search_query": "Shipping delays"
        })

    assert result["web_search_results"] == {}
    assert result["web_search_error"] == (
        "External search is temporarily unavailable."
    )


# ==================================================
# TAVILY TIMEOUT
# ==================================================

def test_web_search_timeout():

    with patch(
        "app.agent.nodes.internet_search",
        side_effect=TimeoutError("Request timed out")
    ):

        result = web_search_node({
            "web_search_query": "Shipping delays"
        })

    assert result["web_search_results"] == {}
    assert result["web_search_error"] != ""


# ==================================================
# INVALID API RESPONSE
# ==================================================

def test_invalid_search_response():

    with patch(
        "app.agent.nodes.internet_search",
        return_value="Invalid response"
    ):

        result = web_search_node({
            "web_search_query": "Shipping delays"
        })

    assert result["web_search_results"] == {}
    assert result["web_search_error"] != ""


# ==================================================
# EMPTY SEARCH RESULTS
# ==================================================

def test_empty_search_results():

    with patch(
        "app.agent.nodes.internet_search",
        return_value={"results": []}
    ):

        result = web_search_node({
            "web_search_query": "Shipping delays"
        })

    assert result["web_search_results"]["results"] == []
    assert result["web_search_error"] == ""