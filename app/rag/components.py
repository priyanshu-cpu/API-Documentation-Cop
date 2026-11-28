from langchain_huggingface import HuggingFaceEmbeddings
import os 
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.config import settings


load_dotenv()


def get_embeddings():
    return HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )


def get_vector_store():
    return Chroma(
        collection_name="api_documents",
        embedding_function=get_embeddings(),
        persist_directory="./data/chroma_db"
    )


def get_text_splitter():
    return RecursiveCharacterTextSplitter(
        chunk_size = 800,
        chunk_overlap = 100
    )


def get_llm():
    return ChatGoogleGenerativeAI(model=settings.LLM_MODEL)
