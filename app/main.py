from fastapi import FastAPI,HTTPException
from app.routers.documents import router as doc_router
from app.routers.chat import router as chat_router
from app.routers.user import router as user_router
from contextlib import asynccontextmanager
from app.rag.components import get_vector_store, get_llm
from dotenv import load_dotenv

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.vector_store = get_vector_store()
    app.state.llm = get_llm()

    yield


app = FastAPI(
    title="API Documentation Copilot",
    version="1.0.0",
    lifespan=lifespan
)



app.include_router(doc_router)
app.include_router(chat_router)
app.include_router(user_router)