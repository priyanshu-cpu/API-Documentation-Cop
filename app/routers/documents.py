from fastapi import APIRouter, File, UploadFile, status, Request, HTTPException, Depends
from sqlalchemy.orm import Session
from app.schemas import  UploadResponse
from app.rag.ingestion import ingest_document 
from tempfile import TemporaryDirectory
from pathlib import Path
from app.models import User, Document
from app.auth import get_current_user
from app.database import get_db


router = APIRouter(prefix='/documents', tags=['Documents'])


@router.post('/upload', response_model=UploadResponse, status_code=201)
def upload_doc(request: Request, file: UploadFile = File(...), user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    filename = file.filename or "document.pdf"

    if not filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Only pdf files are allowed.')

    max_size = 10*1024*1024
    content = file.file.read(max_size+1)

    if len(content) > max_size:
        raise HTTPException(status_code=status.HTTP_413_CONTENT_TOO_LARGE, detail='pdf size must not exceed 10 mb')

    new_document = Document(
        owner_id= user.id,
        filename= filename
    )

    db.add(new_document)
    db.flush()

    with TemporaryDirectory() as temp_dir:
        file_path = Path(temp_dir) / "document.pdf"
        file_path.write_bytes(content)

        try:
            result = ingest_document(
                file_path=str(file_path),
                filename=filename,
                vector_store=request.app.state.vector_store,
                document_id=new_document.id
            )

        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(exc)
            ) from exc

    db.commit()
    db.refresh(new_document)

    return result
        