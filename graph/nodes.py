import os

from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain_openai import OpenAIEmbeddings
from rag.chunking import create_chunks
from rag.vectorstore import create_vectorstore

from utils.youtube_utils import (
    extract_video_id,
    fetch_transcript
)

load_dotenv()


llm = ChatOpenAI(
    model=os.getenv("MODEL_NAME"),
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("BASE_URL")
)

#OPEN AI EMBEDDINGS
embeddings = OpenAIEmbeddings(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("BASE_URL")
)




# -----------------------------
# NODE 1
# -----------------------------

def extract_video_node(state):

    video_id = extract_video_id(
        state["video_url"]
    )

    return {
        "video_id": video_id
    }


# -----------------------------
# NODE 2
# -----------------------------

def transcript_node(state):

    transcript = fetch_transcript(
        state["video_id"]
    )

    return {
        "transcript": transcript
    }


# -----------------------------
# NODE 3
# -----------------------------

# -----------------------------
# NODE 3 : SUMMARY
# -----------------------------

def summary_node(state):

    prompt = f"""
    You are a helpful AI assistant.

    Summarize the following YouTube transcript.

    Transcript:
    {state['transcript']}

    Provide:

    1. Summary
    2. Key Points
    """

    response = llm.invoke(prompt)

    return {
        "summary": response.content
    }


# -----------------------------
# NODE 4 : VECTORSTORE
# -----------------------------

def vectorstore_node(state):

    chunks = create_chunks(
        state["transcript"]
    )

    vectorstore = create_vectorstore(
        chunks
    )

    return {
        "vectorstore": vectorstore
    }