from uuid import uuid4

from langchain_community.document_loaders import PyMuPDFLoader
from langchain_chroma import Chroma

from app.rag.components import get_text_splitter


def ingest_document(
        file_path: str,
        filename: str,
        vector_store: Chroma
):
    loader = PyMuPDFLoader(file_path, mode="page")

    try:
        documents = loader.load()
    except Exception as exc:
        raise ValueError("Unable to load pdf") from exc


    splitter = get_text_splitter()
    chunks = splitter.split_documents(documents)

    if not chunks:
        raise ValueError("No readable text found in PDF")

    document_id = str(uuid4())

    for chunk in chunks:
        chunk.metadata = {
            "document_id": document_id,
            "filename": filename,
            "page": chunk.metadata.get("page", 0) + 1
        }


    vector_store.add_documents(chunks)

    return {
        "document_id": document_id,
        "filename": filename,
        "total_chunks": len(chunks),
        "message": "Document indexed successfully."
    }

