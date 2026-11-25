from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


def ask_question(question: str, document_id: str, vector_store: Chroma, llm):
    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 4, "filter": {"document_id": document_id}}
    )

    documents = retriever.invoke(question)

    if not documents:
        pass