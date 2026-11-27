from fastapi import APIRouter, Request
from app.schemas import AskRequest, AskResponse
from app.rag.retrieval import ask_question


router = APIRouter(prefix='/chat', tags=['Chat'])


@router.post('/ask', response_model=AskResponse)
def chat(body: AskRequest, request: Request):
    return ask_question(
        question=body.question,
        document_id=body.document_id,
        vector_store=request.app.state.vector_store,
        llm= request.app.state.llm
    )

