from langchain_text_splitters import RecursiveCharacterTextSplitter


def create_chunks(transcript):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = splitter.create_documents(
        [transcript]
    )

    return chunks