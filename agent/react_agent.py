import os

from dotenv import load_dotenv

from langchain_openai import ChatOpenAI

from langgraph.prebuilt import create_react_agent

from tools.web_search_tool import (
    web_search_tool
)

from tools.rag_tool import (
    transcript_qa
)

load_dotenv()


llm = ChatOpenAI(
    model=os.getenv("MODEL_NAME"),
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("BASE_URL")
)

agent = create_react_agent(
    llm,
    tools=[
        transcript_qa,
        web_search_tool
    ]
)