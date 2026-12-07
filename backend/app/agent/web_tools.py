from langchain_tavily import TavilySearch
from app.config import settings

search_tool = TavilySearch(
    tavily_api_key=settings.TAVILY_API_KEY,
    max_results=5,
    topic="general"
)


def internet_search(query: str) -> dict:
    """Search the public internet."""
    return search_tool.invoke({"query": query})