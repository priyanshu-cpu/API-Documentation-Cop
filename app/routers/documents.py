from fastapi import APIRouter, File, UploadFile, status, Request, HTTPException
from app.schemas import  UploadResponse
from app.rag.ingestion import ingest_document 
from tempfile import TemporaryDirectory
from pathlib import Path


router = APIRouter(prefix='/documents', tags=['Documents'])


@router.post('/upload', response_model=UploadResponse, status_code=201)
def upload_doc(request: Request, file: UploadFile = File(...)):
    filename = file.filename or "document.pdf"

    if not filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Only pdf files are allowed.')

    max_size = 10*1024*1024
    content = file.file.read(max_size+1)

    if len(content) > max_size:
        raise HTTPException(status_code=status.HTTP_413_CONTENT_TOO_LARGE, detail='pdf size must not exceed 10 mb')

    with TemporaryDirectory() as temp_dir:
        file_path = Path(temp_dir) / "document.pdf"
        file_path.write_bytes(content)

        try:
            result = ingest_document(
                file_path=str(file_path),
                filename=filename,
                vector_store=request.app.state.vector_store
            )
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(exc)
            ) from exc


    return result
        
