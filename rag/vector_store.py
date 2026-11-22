from langchain_chroma import Chroma
from rag.embeddings import embedding


vector_store = Chroma(
    embedding_function=embedding,
    persist_directory='chroma_db',
    collection_name='test_dir'
)
