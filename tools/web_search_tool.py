import os

from dotenv import load_dotenv

from langchain_community.tools.tavily_search import (
    TavilySearchResults
)

load_dotenv()

web_search_tool = TavilySearchResults(
    max_results=5,
    tavily_api_key=os.getenv(
        "TAVILY_API_KEY"
    )
)