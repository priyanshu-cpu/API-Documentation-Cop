from langchain_core.runnables import RunnableParallel, RunnablePassthrough, RunnableLambda
from langchain_core.output_parsers import StrOutputParser
from rag.embeddings import embedding
from rag.vector_store import vector_store
from rag.chunker import splitter
from rag.loader import load_docs
from rag.retriever import retriever
from rag.generator import model, prompt
from pathlib import Path

parser = StrOutputParser()



if vector_store._collection.count() == 0:
    print("DB empty. loading and embedding PDF")

    docs = load_docs('seatline-api-reference.pdf')

    chunks = splitter.split_documents(docs)

    batch_size = 32
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i: i + batch_size]
        vector_store.add_documents(batch)
    print(f"Added {len(chunks)} chunks to Chroma.")
else:
    print(f"loaded existing db with {vector_store._collection.count()} chunks.")


def format_docs(retrieved_docs):
    context_block = []
    for doc in retrieved_docs:
        source = Path(doc.metadata.get("source") or "unknown document").name
        page_index = doc.metadata.get("page")
        page = page_index + 1 if page_index is not None else "unknown"

        context_block.append(
            f"{source}, page {page}\n{doc.page_content}"
        )

    return "\n\n".join(context_block)
    

parallel_chain = RunnableParallel({
    'context': retriever | RunnableLambda(format_docs),
    'question': RunnablePassthrough()
})


main_chain = parallel_chain | prompt | model | parser

