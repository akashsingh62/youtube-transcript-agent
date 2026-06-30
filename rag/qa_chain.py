import os

from dotenv import load_dotenv

from langchain_openai import ChatOpenAI

load_dotenv()


llm = ChatOpenAI(
    model=os.getenv("MODEL_NAME"),
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("BASE_URL")
)


def ask_question(vectorstore, question):

    docs = vectorstore.similarity_search(
        question,
        k=4
    )

    context = "\n\n".join(
        doc.page_content
        for doc in docs
    )

    prompt = f"""
Answer using only the provided context.

Context:
{context}

User Question:
{question}

If the user asks for:
- Quiz → generate MCQs
- Notes → generate study notes
- Summary → generate summary
- Interview Questions → generate interview questions

Answer:
"""

    response = llm.invoke(prompt)

    return response.content