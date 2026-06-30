from langchain_core.tools import tool

from rag.qa_chain import ask_question


@tool
def transcript_qa(question: str):

    """
    Answer questions about the YouTube transcript.
    """

    global VECTORSTORE

    return ask_question(
        VECTORSTORE,
        question
    )