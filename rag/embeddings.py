import os

from dotenv import load_dotenv

from langchain_openai import OpenAIEmbeddings

load_dotenv()


def get_embedding_model():

    return OpenAIEmbeddings(
        api_key=os.getenv("OPENAI_API_KEY"),
        base_url=os.getenv("BASE_URL")
    )