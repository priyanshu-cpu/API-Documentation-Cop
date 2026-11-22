from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document



splitter = RecursiveCharacterTextSplitter(
chunk_size = 200,
chunk_overlap = 30,
)