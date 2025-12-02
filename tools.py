import os
from langchain_community.tools.tavily_search import TavilySearchResults

def get_search_tool():
    """Returns the Tavily search tool."""
    # Requires TAVILY_API_KEY environment variable
    return TavilySearchResults(max_results=3)
