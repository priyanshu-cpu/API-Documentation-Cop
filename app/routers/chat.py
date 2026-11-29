from fastapi import APIRouter, Request, Depends, HTTPException, status
from app.schemas import AskRequest, AskResponse
from app.rag.retrieval import ask_question
from app.models import User, Document
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth import get_current_user


router = APIRouter(prefix='/chat', tags=['Chat'])


@router.post('/ask', response_model=AskResponse)
def chat(body: AskRequest, request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    document = db.get(Document, body.document_id)

    if not document:
        raise HTTPException(status_code=404, detail=' document not found')
    

    if document.owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Can not query with others documents")
    

    return ask_question(
        question=body.question,
        document_id=body.document_id,
        vector_store=request.app.state.vector_store,
        llm= request.app.state.llm
    )

