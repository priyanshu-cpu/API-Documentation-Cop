from pydantic import BaseModel, Field



class UploadResponse(BaseModel):
    message: str = "Document uploaded successfully"
    document_id: str
    filename: str
    total_chunks: int


class AskRequest(BaseModel):
    document_id: str = Field(min_length=1)
    question: str = Field(min_length=1, max_length=4000)



class Source(BaseModel):
    filename: str
    page: int | None = None



class AskResponse(BaseModel):
    answer: str
    sources: list[Source]
